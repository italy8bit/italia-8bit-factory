// L'OCEANO APERTO (PROVA, 13/12/2026, video "Columbus"): onde low poly a facce piatte, periodiche (loop_period P),
// più le navi del 1492 (world/lib/nave.js). La luce la comanda il cielo (lighting.js), come negli altri luoghi.
// spec.ships = [{tipo: 'nao'|'caravella', x, z, ry, phase}], spec.storm = 0..1 (onde più alte, schiuma),
// spec.cam = {eye, target, mm} oppure spec.camFrames (una per fotogramma).
// Unità in metri, y in alto; acqua ferma a y = 0.
import * as THREE from '../vendor/three/three.module.js';
import { hash, pixelTexture } from '../lib/pixel.js';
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
  const A = (1 + 2.2 * storm) * (spec.calm ?? 1);            // calm < 1: acqua di porto / fiume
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
    if (!f0) { f0 = new THREE.Vector3(); if (spec.sunFwd) f0.set(spec.sunFwd[0], 0, spec.sunFwd[1]); else camera.getWorldDirection(f0); f0.y = 0; f0.normalize(); }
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
        if (spec.schiuma !== false && hm > 0.62 * A * (1 - 0.25 * storm) && hash(i, j + t, 9) > 0.35) c.copy(FOAM);   // creste bianche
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

  if (spec.lanterna) {                                     // lanterna sul ponte (notte): fiamma calda + luce puntuale
    const [lx, ly, lz] = spec.lanterna;
    const lm = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.32, 0.22),
      surf({ color: new THREE.Color('#ffc060'), emissive: new THREE.Color('#ff9a30'), emissiveIntensity: 1.6 }));
    lm.position.set(lx, ly, lz); scene.add(lm);
    const cap = new THREE.Mesh(new THREE.ConeGeometry(0.18, 0.16, 4), surf({ color: new THREE.Color('#2a1a10') }));
    cap.position.set(lx, ly + 0.24, lz); scene.add(cap);
    const pl = new THREE.PointLight(0xffa850, 6, 9, 1.6); pl.position.set(lx, ly, lz); scene.add(pl);
  }
  // ---------------------------------------------------------------- segni di terra (scena 7): uccelli marini e un ramo
  // uccelli = {x, y, z, r, n}: stormo che gira in tondo (1 giro per periodo), ali che battono (giri interi in P)
  const birds = [];
  if (spec.uccelli) {
    const U = spec.uccelli, wht = surf({ color: new THREE.Color('#f4f0e8') }), gry = surf({ color: new THREE.Color('#7a7c88'), side: THREE.DoubleSide });
    for (let i = 0; i < (U.n || 5); i++) {
      const g = new THREE.Group();
      const b = new THREE.Mesh(new THREE.SphereGeometry(0.16, 6, 4), wht); b.scale.set(2.2, 1, 1); g.add(b);
      const hd = new THREE.Mesh(new THREE.SphereGeometry(0.1, 6, 4), wht); hd.position.set(0.36, 0.05, 0); g.add(hd);
      const wings = [-1, 1].map(sd => {
        const wg = new THREE.BufferGeometry();
        wg.setAttribute('position', new THREE.Float32BufferAttribute([0.15, 0, 0, -0.2, 0, 0, -0.05, 0, sd * 0.9], 3));
        wg.computeVertexNormals();
        const w = new THREE.Mesh(wg, gry); g.add(w); return w;
      });
      scene.add(g); birds.push({ g, wings, i });
    }
  }
  let ramo = null;
  if (spec.ramo) {
    const br = surf({ color: new THREE.Color('#5a3a20') }), lf = surf({ color: new THREE.Color('#2e7a30'), side: THREE.DoubleSide });
    ramo = new THREE.Group();
    const st = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.08, 1.8, 5), br); st.rotation.z = Math.PI / 2; ramo.add(st);
    const tw = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.04, 0.7, 4), br); tw.position.set(0.3, 0, 0.2); tw.rotation.set(Math.PI / 2, 0, 0.8); ramo.add(tw);
    for (let q = 0; q < 7; q++) {
      const l = new THREE.Mesh(new THREE.CircleGeometry(0.16, 5), lf); l.scale.set(1.8, 1, 1);
      l.position.set(-0.6 + q * 0.22, 0.06, (q % 2 ? 0.14 : -0.14)); l.rotation.set(-Math.PI / 2 + 0.3 * (q % 3 - 1), 0, q); ramo.add(l);
    }
    scene.add(ramo);
  }
  // tavola di legno alla deriva (Columbus v2, hook): spec.tavola = {x, z, ry}; Alex ci sta aggrappato dietro
  let tavola = null;
  if (spec.tavola) {
    const legno = surf({ color: new THREE.Color('#8a5a2e') }), scuro = surf({ color: new THREE.Color('#5a3618') });
    tavola = new THREE.Group();
    [[-0.32, 2.6], [0, 2.9], [0.32, 2.4]].forEach(([z, l], q) => {
      const b = new THREE.Mesh(new THREE.BoxGeometry(l, 0.14, 0.3), q === 1 ? legno : surf({ color: new THREE.Color('#9a6a38') }));
      b.position.set(q * 0.12 - 0.1, 0, z); b.castShadow = true; tavola.add(b);
    });
    for (const x of [-0.8, 0.9]) { const c = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.18, 1.0), scuro); c.position.set(x, 0.08, 0); tavola.add(c); }
    tavola.rotation.y = spec.tavola.ry || 0; scene.add(tavola);
  }
  function segni(tau) {
    const ph = tau / P;
    if (tavola) {
      const { x, z } = spec.tavola;
      tavola.position.set(x, height(x, z, tau) + 0.03, z);
      tavola.rotation.x = 0.05 * Math.sin(TAU * ph * 2); tavola.rotation.z = 0.06 * Math.cos(TAU * ph * 2 + 0.5);
    }
    if (spec.uccelli) {
      const U = spec.uccelli, n = U.n || 5;
      for (const { g, wings, i } of birds) {
        const a = TAU * (ph + i / n), r = (U.r || 8) * (0.8 + 0.25 * ((i * 7) % 3));
        g.position.set(U.x + Math.cos(a) * r, U.y + 0.8 * Math.sin(TAU * (ph * 2 + i / n)) + (i % 3) * 0.7, U.z + Math.sin(a) * r);
        g.rotation.set(0.25, -a - Math.PI / 2, 0);
        const fl = 0.7 * Math.sin(TAU * (ph * 10 + i * 0.37));
        wings[0].rotation.x = -fl; wings[1].rotation.x = fl;
      }
    }
    if (ramo) {
      const [rx, rz] = spec.ramo;
      ramo.position.set(rx, height(rx, rz, tau) + 0.02, rz);
      ramo.rotation.set(0.08 * Math.sin(TAU * ph * 2), 0.4 + 0.15 * Math.sin(TAU * ph), 0.06 * Math.cos(TAU * ph * 2));
    }
  }
  const islU = isl ? island(scene, surf, isl, height, P) : null;
  if (spec.porto) porto(scene, surf, spec.porto);

  // ---------------------------------------------------------------- navi
  // le navi stanno più alte del mare quanto basta perché le onde non entrino mai sul ponte (Giulio, 14/12).
  // Stessa formula in tools/proof_columbus.py (piedi di Alex).
  const LIFT = spec.shipLift ?? (0.25 + 0.8 * WAVES.reduce((q, v) => q + v.a, 0));
  const ships = (spec.ships ?? [{ tipo: 'nao', x: 0, z: 0, ry: 0 }]).map((d, i) => {
    const s = ship(surf, { tipo: d.tipo || 'nao', seed: i + 1 });
    s.group.position.set(d.x || 0, LIFT, d.z || 0); s.group.rotation.y = d.ry || 0;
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
    if (islU) islU(tau);
    segni(tau);
  }
  const anchors = {};
  if (ships.length) { const s0 = ships[0].s, d0 = ships[0].d; anchors.prua = new THREE.Vector3((d0.x || 0) + s0.length / 2 - 2.6, s0.deckY + 0.6, d0.z || 0); }
  if (isl) anchors.spiaggia = new THREE.Vector3(isl.x + isl.r * 0.8, 0.4, isl.z + isl.r * 0.55);
  return { scene, camera, anchors,
    post: { fogColor: [0.7, 0.8, 0.9], fogNear: 80, fogFar: 900, fogSteps: 4, fogMax: 0.5, sat: 1.08, ditherBias: 0.55 }, update };
}

// ---------------------------------------------------------------- l'isola (Guanahani): sabbia, prato, palme, rocce
// isl = {x, z, r}: disco di sabbia che sale piano dal mare, interno verde, palme in codice (tronco curvo + foglie).
function island(scene, surf, isl, height, LP) {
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
  return isl.villaggio ? villaggio(scene, surf, isl, P, rings, rnd, height, LP) : null;
}

// ---------------------------------------------------------------- i Lucayan, SOLO DA LONTANO (scelta di Giulio, 13/12)
// Villaggio sul bordo del prato: capanne tonde col tetto di paglia, un fuoco col fumo, canoe tirate in secca e una in
// acqua con due rematori minuscoli. Niente primi piani, niente volti: gente e vita viste dalla nave.
function villaggio(scene, surf, isl, P, rings, rnd, height, LP) {
  const a0 = isl.villaggio.a ?? 0.6;                     // angolo del villaggio sull'isola (verso la spiaggia)
  // vuoto (Columbus v2, "suffering"): nessuno, fuoco spento senza fumo, canoe abbandonate, un tetto ceduto
  const vuoto = !!isl.villaggio.vuoto;
  const wall = surf({ color: new THREE.Color('#a8804c') }), wall2 = surf({ color: new THREE.Color('#7a5630') });
  const thatch = surf({ color: new THREE.Color('#d4aa5c') }), thatch2 = surf({ color: new THREE.Color('#a87e3a') });
  const dark = surf({ color: new THREE.Color('#2a1a10') });
  const at = (a, u) => P(a, Math.min(rings, Math.max(0, Math.round(u * rings))));
  const huts = [[0, 0.56, 1.25], [-0.16, 0.5, 1], [0.15, 0.5, 1.05], [-0.08, 0.42, 0.9], [0.1, 0.4, 0.85], [0.24, 0.6, 0.95], [-0.25, 0.6, 0.9]];
  huts.forEach(([da, u, sc], i) => {
    const b = at(a0 + da, u), a = a0 + da, g = new THREE.Group();
    const w = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 1.6, 1.7, 12), i % 2 ? wall : wall2); w.position.y = 0.85;
    const r = new THREE.Mesh(new THREE.ConeGeometry(2.3, 2.2, 12), thatch); r.position.y = 2.7;   // tetto basso e largo
    const band = new THREE.Mesh(new THREE.CylinderGeometry(2.0, 2.32, 0.35, 12), thatch2); band.position.y = 1.78;
    const top = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.12, 0.5, 5), wall2); top.position.y = 3.95;
    const door = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 1.2), dark); door.position.set(1.62, 0.6, 0); door.rotation.y = Math.PI / 2;
    for (const m of [w, r, band, top]) { m.castShadow = true; m.receiveShadow = true; g.add(m); }
    g.add(door);
    g.position.set(b[0], b[1] - 0.15, b[2]); g.rotation.y = -a; g.scale.setScalar(sc); scene.add(g);
    if (vuoto && i === 3) { r.rotation.z = 0.45; r.position.set(0.5, 2.0, 0); band.visible = false; top.visible = false; }
  });
  // fuoco: anello di pietre, fiamma arancio, fumo a sbuffi periodici (giri interi in LP)
  const fb = at(a0, 0.68);
  const flame = surf({ color: new THREE.Color('#ff9a2a'), emissive: new THREE.Color('#ff6a10'), emissiveIntensity: 1.2 });
  const fl = new THREE.Mesh(new THREE.ConeGeometry(0.35, 0.9, 6), flame); fl.position.set(fb[0], fb[1] + 0.45, fb[2]); scene.add(fl);
  fl.visible = !vuoto;
  if (vuoto) {                                            // cenere e due tizzoni spenti
    const ash = surf({ color: new THREE.Color('#3a3634') });
    const c0 = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.5, 0.08, 8), ash); c0.position.set(fb[0], fb[1] + 0.04, fb[2]); scene.add(c0);
    for (const r of [0.4, -0.7]) { const t = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.07, 0.9, 5), ash);
      t.position.set(fb[0], fb[1] + 0.12, fb[2]); t.rotation.set(Math.PI / 2, r, 0); scene.add(t); }
  }
  const stone = surf({ color: new THREE.Color('#7a7a80') });
  for (let i = 0; i < 7; i++) { const st = new THREE.Mesh(new THREE.DodecahedronGeometry(0.22, 0), stone);
    st.position.set(fb[0] + 0.6 * Math.cos(i), fb[1] + 0.05, fb[2] + 0.6 * Math.sin(i)); scene.add(st); }
  const NP = 18, puffs = [];
  for (let i = 0; i < NP; i++) {
    const m = surf({ color: new THREE.Color(i % 2 ? '#e4e0dc' : '#c8c4c4'), emissive: new THREE.Color('#5a5658') });
    const s = new THREE.Mesh(new THREE.IcosahedronGeometry(0.6, 0), m); s.visible = !vuoto; scene.add(s); puffs.push(s);
  }
  // canoe scavate nel tronco: tre in secca sulla sabbia bagnata, una in acqua con due rematori
  const wood = surf({ color: new THREE.Color('#6e4626') }), inside = surf({ color: new THREE.Color('#3a2414') });
  const skin = surf({ color: new THREE.Color('#8a5232') }), hair = surf({ color: new THREE.Color('#1a1010') });
  const canoe = (rowers) => {
    const g = new THREE.Group();
    const h = new THREE.Mesh(new THREE.SphereGeometry(1, 12, 6, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), wood);
    h.scale.set(3.0, 0.5, 0.5); h.position.y = 0.45; h.castShadow = true; g.add(h);
    const ins = new THREE.Mesh(new THREE.CircleGeometry(1, 14), inside); ins.rotation.x = -Math.PI / 2;
    ins.scale.set(2.8, 0.38, 1); ins.position.y = 0.42; g.add(ins);
    for (let q = 0; q < rowers; q++) {                  // rematore: busto e testa, sagome minuscole
      const x = q ? -1.2 : 1.1;
      const b = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.22, 0.7, 6), skin); b.position.set(x, 0.75, 0); g.add(b);
      const hd = new THREE.Mesh(new THREE.SphereGeometry(0.17, 6, 4), skin); hd.position.set(x, 1.25, 0); g.add(hd);
      const hr = new THREE.Mesh(new THREE.SphereGeometry(0.18, 6, 3, 0, Math.PI * 2, 0, Math.PI / 2), hair); hr.position.set(x, 1.28, 0); g.add(hr);
      const pd = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 1.6, 4), wall2);
      pd.position.set(x + 0.2, 0.7, 0.45); pd.rotation.x = 0.5; pd.rotation.z = 0.6; g.add(pd);
    }
    scene.add(g); return g;
  };
  [[-0.1, 0.4], [0.02, -0.2], [0.14, 0.3]].forEach(([da, ry]) => {
    const b = at(a0 + da, 0.92); const c = canoe(0); c.position.set(b[0], b[1] - 0.3, b[2]); c.rotation.y = -(a0 + da) + Math.PI / 2 + ry;
  });
  const wa = a0 - 0.15, wr = isl.r * 1.2;
  const cw = canoe(vuoto ? 0 : 2), wx = isl.x + Math.cos(wa) * wr, wz = isl.z + Math.sin(wa) * wr;
  cw.rotation.y = -wa;                                    // scivola parallela alla costa
  return (tau) => {
    const ph = tau / LP;
    cw.position.set(wx, height(wx, wz, tau) - 0.25, wz);
    cw.rotation.z = vuoto ? 0.5 : 0.06 * Math.sin(Math.PI * 2 * ph * 2);   // vuota: alla deriva, inclinata
    fl.scale.set(1, 0.85 + 0.25 * Math.abs(Math.sin(Math.PI * 2 * ph * 8)), 1);
    puffs.forEach((s, i) => {
      const f = (ph * 4 + i / NP) % 1;                  // 4 giri di fumo per periodo
      s.position.set(fb[0] + 2.6 * f * f + 0.25 * Math.sin(6 * f + i), fb[1] + 0.8 + 8 * f, fb[2] - 1.2 * f * f);
      s.rotation.set(i, 2 * f, i * 0.5);                // opachi (lo stile V3 non vuole trasparenze): crescono e si sciolgono
      s.scale.setScalar(Math.max(0.001, (0.7 + 1.6 * f) * Math.min(1, f * 10) * Math.sqrt(1 - f)));
    });
  };
}

// ---------------------------------------------------------------- il porto di Palos (1492), sul fiume
// po = {z: riva}: la riva corre lungo x a z = po.z; terra verso +z. Molo di legno parallelo alla nave (che sta in z = 0),
// passerella verso la riva, banchina di pietra, casse e barili, gru di legno, case bianche a tetti di coppi, chiesa col
// campanile sulla collina, pini a ombrello e qualche palma. Niente scritte, stemmi o insegne.
function porto(scene, surf, po) {
  const Z = po.z ?? 14, rnd = (i, s) => Math.abs(Math.sin(i * 12.9898 + s * 78.233) * 43758.5453) % 1;
  const add = (geo, mat, x, y, z, { ry = 0, cast = true } = {}) => {
    const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.y = ry; m.castShadow = cast; m.receiveShadow = true; scene.add(m); return m; };
  const tex = (size, fn, rep = [1, 1]) => { const t = pixelTexture(size, fn); t.repeat.set(rep[0], rep[1]); return t; };
  const earth = surf({ map: tex(32, (x, y) => ['crema', 0.42 + 0.08 * (hash(x >> 2, y >> 2, 3) - 0.5) - (hash(x, y, 4) > 0.9 ? 0.08 : 0)], [40, 20]) });
  const stone = surf({ map: tex(16, (x, y) => ['pietra', (y % 4 === 3 || (x + (y >> 2) * 3) % 8 === 7) ? 0.35 : 0.6 + 0.08 * (hash(x >> 3, y >> 2, 5) - 0.5)], [60, 1]) });
  const plank = surf({ map: tex(16, (x, y) => ['legno', (x % 4 === 3 ? 0.3 : 0.52) + 0.08 * (hash(x >> 2, y >> 3, 6) - 0.5)], [6, 1]) });
  const wood = surf({ color: new THREE.Color('#6a4024') }), dark = surf({ color: new THREE.Color('#2e1a10') });
  const white = surf({ map: tex(16, (x, y) => ['bianco', 0.88 - (hash(x >> 1, y >> 1, 7) > 0.85 ? 0.06 : 0)]) });
  const ochreWall = surf({ color: new THREE.Color('#f0d8a8') });
  const roof = [surf({ color: new THREE.Color('#c0582e') }), surf({ color: new THREE.Color('#a8482a') }), surf({ color: new THREE.Color('#d06a3a') })];
  const hole = surf({ color: new THREE.Color('#3a2a26') });
  // terra e banchina
  add(new THREE.BoxGeometry(400, 2.4, 200), earth, 0, 0.0, Z + 100, { cast: false });
  add(new THREE.BoxGeometry(400, 3.2, 1.2), stone, 0, -0.4, Z + 0.4, { cast: false });
  // collina dietro il paese (gobbe di terra)
  for (let i = 0; i < 6; i++) {
    const g = new THREE.SphereGeometry(30 + 14 * rnd(i, 1), 10, 6); g.scale(1, 0.32, 0.7);
    add(g, earth, -90 + i * 38 + 10 * rnd(i, 2), 0.5, Z + 75 + 20 * rnd(i, 3), { cast: false });
  }
  // molo parallelo alla nave + passerella verso la riva
  const deckY = 1.15;
  add(new THREE.BoxGeometry(26, 0.22, 3.2), plank, 0, deckY, 6.0);
  add(new THREE.BoxGeometry(3.4, 0.22, Z - 6.6), plank, 6, deckY, (Z + 6.6) / 2, { ry: 0 }).material = plank;
  for (let x = -12; x <= 12; x += 2.6) for (const z of [4.5, 7.5]) add(new THREE.CylinderGeometry(0.16, 0.18, 3.4, 6), wood, x, deckY - 1.6, z);
  for (let z = 8; z < Z; z += 2.4) for (const x of [4.4, 7.6]) add(new THREE.CylinderGeometry(0.16, 0.18, 3.4, 6), wood, x, deckY - 1.6, z);
  for (let x = -12; x <= 12; x += 6) add(new THREE.CylinderGeometry(0.2, 0.2, 0.7, 6), dark, x, deckY + 0.45, 4.55);   // bitte
  // casse, barili, sacchi sul molo e sulla banchina
  const crate = surf({ color: new THREE.Color('#9a6a3a') }), barrel = surf({ color: new THREE.Color('#7a4a24') }), sack = surf({ color: new THREE.Color('#d8c49a') });
  for (let i = 0; i < 26; i++) {
    const onQuay = i > 9, x = onQuay ? -40 + 80 * rnd(i, 4) : -11 + 22 * rnd(i, 4), z = onQuay ? Z + 2 + 5 * rnd(i, 5) : 5.4 + 1.4 * rnd(i, 5);
    const y = onQuay ? 1.2 : deckY + 0.11, k = rnd(i, 6);
    if (k < 0.4) add(new THREE.BoxGeometry(0.9, 0.8, 0.9), crate, x, y + 0.4, z, { ry: k * 3 });
    else if (k < 0.75) add(new THREE.CylinderGeometry(0.36, 0.36, 0.95, 8), barrel, x, y + 0.48, z);
    else { const g = new THREE.SphereGeometry(0.45, 7, 5); g.scale(1, 0.6, 0.8); add(g, sack, x, y + 0.25, z, { ry: k * 4 }); }
  }
  // gru di legno sulla banchina (palo, braccio, corda)
  add(new THREE.BoxGeometry(0.4, 7, 0.4), wood, -18, 4.6, Z + 2);
  add(new THREE.BoxGeometry(6, 0.35, 0.35), wood, -16.2, 7.9, Z + 2, { ry: 0.3 });
  add(new THREE.CylinderGeometry(0.04, 0.04, 4, 4), dark, -13.6, 5.9, Z + 1.2);
  // barche a remi
  for (let i = 0; i < 4; i++) {
    const g = new THREE.SphereGeometry(1, 8, 4, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2); g.scale(2.2, 0.55, 0.8);
    add(g, wood, -36 + i * 9 + 3 * rnd(i, 7), 0.35, Z - 2.5 - 2 * rnd(i, 8), { ry: 0.3 * (rnd(i, 9) - 0.5) });
  }
  // case: file sulla banchina e su per la collina; muri bianchi (qualcuno ocra), tetti a padiglione di coppi
  function house(x, z, w, d, h, i) {
    const wall = rnd(i, 10) > 0.8 ? ochreWall : white;
    const base = 1.2 + Math.max(0, (z - Z - 20) * 0.12);
    add(new THREE.BoxGeometry(w, h, d), wall, x, base + h / 2, z);
    const r = new THREE.CylinderGeometry(0.0, Math.hypot(w, d) / 2 * 1.08, h * 0.32 + 0.6, 4); r.rotateY(Math.PI / 4); r.scale(w / Math.max(w, d), 1, d / Math.max(w, d));
    add(r, roof[i % 3], x, base + h + h * 0.16 + 0.3, z);
    add(new THREE.BoxGeometry(1.0, 1.9, 0.1), hole, x - w * 0.2, base + 0.95, z - d / 2 - 0.03, { cast: false });    // porta
    for (let k = 0; k < Math.floor(w / 2.4); k++)                                                                  // finestrelle
      add(new THREE.BoxGeometry(0.6, 0.7, 0.1), hole, x - w / 2 + 1.4 + k * 2.4, base + h - 1.1, z - d / 2 - 0.03, { cast: false });
  }
  let i = 0;
  for (let row = 0; row < 5; row++) for (let c = -7; c <= 7; c++) {
    if (row === 0 && Math.abs(c) < 2) continue;                           // spazio davanti alla passerella
    const w = 5 + 3 * rnd(i, 11), d = 5 + 2 * rnd(i, 12), h = 4 + 3 * rnd(i, 13) - row * 0.2;
    house(c * 9 + 2 * rnd(i, 14), Z + 9 + row * 10 + 2 * rnd(i, 15), w, d, h, i); i++;
  }
  // chiesa sulla collina: navata, abside, campanile con cuspide (niente croci né scritte)
  const cz = Z + 62, cy = 1.2 + (cz - Z - 20) * 0.12;
  add(new THREE.BoxGeometry(18, 9, 9), ochreWall, -8, cy + 4.5, cz);
  const nr = new THREE.CylinderGeometry(0.1, 7, 4, 4, 1); nr.rotateY(Math.PI / 4); nr.scale(1.8, 1, 0.9); add(nr, roof[1], -8, cy + 11, cz);
  add(new THREE.BoxGeometry(5, 16, 5), ochreWall, 4, cy + 8, cz - 1);
  add(new THREE.BoxGeometry(5.4, 0.6, 5.4), white, 4, cy + 16.3, cz - 1);
  for (const dx of [-1, 1]) add(new THREE.BoxGeometry(1.0, 2.2, 0.2), hole, 4 + dx * 1.2, cy + 13.5, cz - 3.55, { cast: false });   // celle campanarie
  const sp = new THREE.CylinderGeometry(0, 3.4, 5, 4); sp.rotateY(Math.PI / 4); add(sp, roof[0], 4, cy + 19.1, cz - 1);
  // pini a ombrello e qualche palma
  const trunk = surf({ color: new THREE.Color('#6a4a30') }), pine = [surf({ color: new THREE.Color('#2e6a34') }), surf({ color: new THREE.Color('#4a8a3a') })];
  for (let k = 0; k < 18; k++) {
    const x = -80 + 160 * rnd(k, 20), z = Z + 50 + 40 * rnd(k, 21), y = 1.2 + (z - Z - 20) * 0.12, h = 9 + 4 * rnd(k, 22);
    add(new THREE.CylinderGeometry(0.3, 0.45, h * 0.8, 5), trunk, x, y + h * 0.4, z);
    const c1 = new THREE.SphereGeometry(h * 0.42, 9, 4); c1.scale(1, 0.38, 1); add(c1, pine[0], x, y + h * 0.86, z);
    const c2 = new THREE.SphereGeometry(h * 0.28, 8, 4); c2.scale(1, 0.4, 1); add(c2, pine[1], x - h * 0.1, y + h * 0.97, z - h * 0.08);
  }
}
