// LA ROTONDA (PROVA, 18/12/2026, video "La freccia", scena 3): rotonda di paese inventata, nessun marchio, nessuna scritta.
// Centro in (0, 0), y in alto. Aiuola tonda (r 5,5) con prato, siepe bassa, alberi tondi (niente cipressi a cono) e
// fiori; anello d'asfalto fino a r 11,5; quattro bracci larghi 9 m (±x, ±z) con strisce pedonali e "denti di squalo";
// marciapiedi e case colorate agli angoli.
// Si guida a destra: in rotonda si gira in senso antiorario visto dall'alto (da sud si va prima verso est).
// Auto: "gialla" (quella che non mette la freccia: le sue frecce restano SEMPRE spente) arriva da sud ed entra; "verde"
// (l'auto di Alex, stesso verde dell'abitacolo) aspetta dietro, sul braccio sud.
//  spec.giallaS = metri percorsi (fisso, per i fogli) oppure spec.giallaFrames (uno per fotogramma);
//  spec.verdeZ  = z dell'auto di Alex sul braccio sud (default 21).
// Camera: spec.cam = {eye, target, mm} oppure spec.camFrames.
import * as THREE from '../vendor/three/three.module.js';
import { pixelTexture, hash, smooth } from '../lib/pixel.js';
import { matTex } from '../lib/library.js';
import { styleOf } from '../lib/style.js';
import { aim } from '../lib/landscape.js';
import { utilitaria, suv } from '../lib/auto_kit.js';

export const CAM = { eye: [26, 30, 34], target: [0, 0, 2], mm: 24 };
const R_ISOLA = 5.5, R_ANELLO = 11.5, R_CORSIA = 8.4, BR = 4.5, LANE = 2.2;

// percorso della gialla: braccio sud (corsia di destra, verso -z) -> curva d'ingresso -> anello antiorario
export function percorso(n = 900) {
  const pts = [];
  for (let z = 46; z > 13.5; z -= 0.5) pts.push([LANE, z]);
  // curva di Bézier dall'ultimo punto dritto all'anello (angolo -60 gradi, cioè a sud-est)
  const a0 = -Math.PI / 3, A = [LANE, 13.5], B = [LANE, 10.5];
  const E = [R_CORSIA * Math.cos(a0), -R_CORSIA * Math.sin(a0)];
  const T = [-Math.sin(a0), -Math.cos(a0)];                  // tangente antioraria in a0 (dx/da, dz/da normalizzati)
  const C = [E[0] - 2.2 * T[0], E[1] - 2.2 * T[1]];
  for (let i = 1; i <= 20; i++) {
    const u = i / 20, v = 1 - u;
    pts.push([v * v * v * A[0] + 3 * v * v * u * B[0] + 3 * v * u * u * C[0] + u * u * u * E[0],
      v * v * v * A[1] + 3 * v * v * u * B[1] + 3 * v * u * u * C[1] + u * u * u * E[1]]);
  }
  for (let i = 1; i < n; i++) { const a = a0 + i * 0.02; pts.push([R_CORSIA * Math.cos(a), -R_CORSIA * Math.sin(a)]); }
  const s = [0];
  for (let i = 1; i < pts.length; i++) s.push(s[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  return { pts, s };
}
const PERC = percorso();
function lungo(sv) {
  const { pts, s } = PERC;
  let i = 1; while (i < s.length - 1 && s[i] < sv) i++;
  const u = Math.min(1, Math.max(0, (sv - s[i - 1]) / (s[i] - s[i - 1] || 1)));
  const p = [pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * u, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * u];
  const dir = Math.atan2(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);   // angolo del moto (0 = +z)
  return { p, dir };
}

export async function create(spec, { W, H }) {
  const ST = styleOf(spec), P = spec.loop_period || 8;
  const surf = (o) => ST.surf(o);
  const C = {};
  const col = (hex) => C[hex] || (C[hex] = surf({ color: new THREE.Color(hex) }));
  const glow = (hex) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex) });
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 1500);
  scene.add(camera);
  const LT = spec.light || null;
  scene.add(LT ? new THREE.HemisphereLight(new THREE.Color(LT.hemi_sky), new THREE.Color(LT.hemi_ground), LT.hemi_i)
    : new THREE.HemisphereLight(0xdff2ff, 0x8a6a50, 1.2));
  const sun = new THREE.DirectionalLight(0xfff0d8, 2.2);
  sun.position.set(-30, 45, -20); sun.target.position.set(0, 0, 0);
  sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0005;
  Object.assign(sun.shadow.camera, { left: -50, right: 50, top: 50, bottom: -50, near: 1, far: 160 });
  scene.add(sun, sun.target);

  const put = (geo, mat, x, y, z, { rx = 0, ry = 0, rz = 0, cast = true, parent = scene } = {}) => {
    const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.set(rx, ry, rz);
    m.castShadow = cast; m.receiveShadow = true; parent.add(m); return m;
  };
  const box = (w, h, d, mat, x, y, z, o) => put(new THREE.BoxGeometry(w, h, d), mat, x, y + h / 2, z, o);
  const cyl = (rt, rb, h, mat, x, y, z, seg = 16, o) => put(new THREE.CylinderGeometry(rt, rb, h, seg), mat, x, y, z, o);
  const rnd = (i, s = 1) => hash(i, s, 41);

  // ---------------------------------------------------------------- materiali
  const asf = pixelTexture(32, (x, y) => ['grigi', 0.3 + 0.06 * (smooth(x, y, 8, 3) - 0.5) + (hash(x, y, 4) > 0.93 ? 0.05 : 0)]);
  asf.repeat.set(30, 30); asf.wrapS = asf.wrapT = THREE.RepeatWrapping;
  const asfalto = surf({ map: asf });
  const marc = pixelTexture(16, (x, y) => ['pietra', 0.62 + 0.05 * (hash(x, y, 2) - 0.5) - ((x % 8 === 0 || y % 8 === 0) ? 0.08 : 0)]);
  marc.repeat.set(40, 40);
  const marciapiede = surf({ map: marc });
  const prato = surf({ map: pixelTexture(16, (x, y) => ['prato', 0.42 + 0.12 * (smooth(x, y, 4, 5) - 0.5) + (hash(x, y, 8) > 0.9 ? 0.08 : 0)]) });
  prato.map.repeat.set(4, 4);
  const bianco = col('#f2efe6'), cordolo = col('#d9d3c4');
  const intonaci = [];
  for (const n of ['intonaco_ocra', 'intonaco_rosa', 'intonaco_giallo', 'intonaco_bianco']) intonaci.push(surf({ map: await matTex(n, [1, 1], { soft: ST.soft }) }));

  // ---------------------------------------------------------------- terreno, asfalto, isola
  box(400, 0.1, 400, marciapiede, 0, -0.1, 0, { cast: false });                                   // marciapiedi ovunque
  put(new THREE.CylinderGeometry(R_ANELLO, R_ANELLO, 0.1, 64), asfalto, 0, -0.03, 0, { cast: false });
  for (const [w, d, x, z] of [[2 * BR, 80, 0, 50], [2 * BR, 80, 0, -50], [80, 2 * BR, 50, 0], [80, 2 * BR, -50, 0]])
    box(w, 0.1, d, asfalto, x, -0.08, z, { cast: false });
  // isola: cordolo chiaro, prato bombato, siepe bassa, alberi tondi, fiori
  cyl(R_ISOLA, R_ISOLA, 0.18, cordolo, 0, 0.09, 0, 64, { cast: false });
  put(new THREE.SphereGeometry(40, 64, 4, 0, Math.PI * 2, 0, Math.asin((R_ISOLA - 0.2) / 40)), prato, 0, 0.17 - 40 * Math.cos(Math.asin((R_ISOLA - 0.2) / 40)), 0, { cast: false });   // prato appena bombato
  const siepe = col('#3f7f36');
  for (let i = 0; i < 36; i++) {
    const a = i / 36 * Math.PI * 2;
    put(new THREE.IcosahedronGeometry(0.42, 0), siepe, (R_ISOLA - 0.55) * Math.cos(a), 0.45, (R_ISOLA - 0.55) * Math.sin(a), { ry: a });
  }
  for (const [x, z, s] of [[-1.4, -0.9, 1.0], [1.6, 0.6, 0.85], [0.2, 1.9, 0.7]]) {
    cyl(0.14 * s, 0.2 * s, 2.2 * s, col('#6a4a2e'), x, 0.6 + 1.1 * s, z, 8);
    put(new THREE.IcosahedronGeometry(1.4 * s, 1), col('#4c923e'), x, 0.6 + 3.0 * s, z);
    put(new THREE.IcosahedronGeometry(0.95 * s, 1), col('#5aa246'), x + 0.5 * s, 0.6 + 3.6 * s, z - 0.3 * s);
  }
  for (let i = 0; i < 40; i++) {
    const a = rnd(i, 3) * Math.PI * 2, r = 1 + rnd(i, 4) * 3;
    box(0.22, 0.22, 0.22, col(['#d23424', '#f4d13c', '#f6efe0', '#e85a8a'][i % 4]), r * Math.cos(a), 0.55, r * Math.sin(a), { cast: false });
  }
  // segnaletica orizzontale (niente scritte): bordo dell'anello, denti di squalo, strisce pedonali, mezzeria dei bracci
  for (let i = 0; i < 48; i++) {
    const a = i / 48 * Math.PI * 2;
    if (i % 2) continue;
    box(0.18, 0.012, 1.0, bianco, (R_ANELLO - 0.4) * Math.cos(a), 0.02, (R_ANELLO - 0.4) * Math.sin(a), { ry: -a, cast: false });
  }
  for (const ry of [0, Math.PI / 2, Math.PI, -Math.PI / 2]) {
    const arm = new THREE.Group(); arm.rotation.y = ry; scene.add(arm);
    const o = { parent: arm, cast: false };
    for (let k = 0; k < 5; k++) {                                                                 // denti di squalo, corsia d'ingresso
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute([-0.3, 0, 0, 0.3, 0, 0, 0, 0, -0.6], 3)); g.computeVertexNormals();
      put(g, bianco, 0.5 + k * 0.8, 0.025, R_ANELLO + 1.2, o);
    }
    box(BR, 0.012, 0.25, bianco, BR / 2, 0.02, R_ANELLO + 0.5, o);
    for (let k = 0; k < 7; k++) box(0.55, 0.012, 2.6, bianco, -BR + 0.6 + k * 1.3, 0.02, R_ANELLO + 5, o);   // strisce pedonali
    for (let z = R_ANELLO + 8; z < 70; z += 5) box(0.15, 0.012, 2.6, bianco, 0, 0.02, z, o);              // mezzeria
    box(0.15, 0.012, 7.5, bianco, 0, 0.02, R_ANELLO + 4.2, { parent: arm, cast: false });
    // spartitraffico a goccia all'ingresso del braccio
    box(0.7, 0.16, 3.2, cordolo, 0, 0, R_ANELLO + 2.2, { parent: arm });
  }

  // ---------------------------------------------------------------- case agli angoli e lungo i bracci
  const finestra = (x, y, z, ry) => {
    const f = new THREE.Group(); f.position.set(x, y, z); f.rotation.y = ry; scene.add(f);
    box(0.85, 1.25, 0.06, col('#2a2630'), 0, 0, 0, { parent: f });
    for (const d of [-0.66, 0.66]) box(0.44, 1.25, 0.06, col('#3e7a4a'), d, 0, 0.05, { parent: f });   // persiane verdi
    box(1.05, 0.07, 0.2, col('#e9e2d2'), 0, -0.06, 0.06, { parent: f });
  };
  let n = 0;
  const casa = (cx, cz, w, d, h, ry) => {
    const mat = intonaci[n % intonaci.length]; n++;
    const g = new THREE.Group(); g.position.set(cx, 0, cz); g.rotation.y = ry; scene.add(g);
    box(w, h, d, mat, 0, 0, 0, { parent: g });
    box(w + 0.5, 0.3, d + 0.5, col('#b5532f'), 0, h, 0, { parent: g });                            // gronda in cotto
    const roof = new THREE.Mesh(new THREE.CylinderGeometry(0.01, (Math.max(w, d) + 0.6) * 0.72, 1.6, 4), col('#c96f4f'));
    roof.position.set(0, h + 1.1, 0); roof.rotation.y = Math.PI / 4; roof.scale.set(w / Math.max(w, d), 1, d / Math.max(w, d));
    roof.castShadow = true; g.add(roof);
    // finestre sul lato che guarda la strada (+z locale)
    const ww = new THREE.Vector3();
    for (let fy = 1.8; fy < h - 1.0; fy += 2.8) for (let fx = -w / 2 + 1.3; fx < w / 2 - 0.9; fx += 2.2) {
      ww.set(fx, fy, d / 2 + 0.03).applyAxisAngle(new THREE.Vector3(0, 1, 0), ry).add(new THREE.Vector3(cx, 0, cz));
      finestra(ww.x, ww.y, ww.z, ry);
    }
    box(1.2, 2.2, 0.08, col('#5e3418'), 0, 0, d / 2 + 0.02, { parent: g });                       // portone
  };
  // quattro angoli: case che guardano la rotonda (in diagonale) e file lungo i bracci
  for (const [sx, sz] of [[1, 1], [-1, 1], [1, -1], [-1, -1]]) {
    const ry = Math.atan2(-sx, -sz);
    casa(sx * 17, sz * 17, 9, 7, 8 + 3 * rnd(sx + 3, sz + 3), ry);
    for (let k = 0; k < 6; k++) {
      const off = 26 + k * 9.5, h = 7 + 5 * rnd(k, sx * 2 + sz + 9);
      casa(sx * (BR + 3 + 3.5), sz * off, 7, 8.6, h, sx > 0 ? -Math.PI / 2 : Math.PI / 2);       // lungo i bracci nord/sud
      casa(sx * off, sz * (BR + 3 + 3.5), 8.6, 7, h + 1, sz > 0 ? Math.PI : 0);                  // lungo i bracci est/ovest
    }
  }
  // lampioni sui marciapiedi attorno all'anello
  for (let i = 0; i < 8; i++) {
    const a = (i + 0.5) / 8 * Math.PI * 2, r = R_ANELLO + 1.4;
    cyl(0.07, 0.09, 5, col('#3a3a3e'), r * Math.cos(a), 2.5, r * Math.sin(a), 8);
    box(0.5, 0.15, 0.3, col('#3a3a3e'), (r - 0.3) * Math.cos(a), 5, (r - 0.3) * Math.sin(a));
  }

  // ---------------------------------------------------------------- auto
  const gialla = utilitaria(col, glow, '#f4c63c');
  const verde = utilitaria(col, glow, '#86c091', { tetto: '#4f8a5c' });              // tetto più scuro (Giulio, 18/12)
  scene.add(gialla.g, verde.g);
  gialla.g.visible = spec.gialla !== false;
  // il SUV nero (scena 4): stesso percorso della gialla, spec.suvS (metri) o spec.suvFrames; spec.suv = true per mostrarlo
  const nero = suv(col, glow);
  nero.g.visible = !!spec.suv; scene.add(nero.g);
  nero.g.traverse(o => { o.userData.davanti = 'suv'; });          // maschera del SUV per IMPACT (soloDavanti: 'suv')
  const vz = spec.verdeZ ?? 21;
  verde.g.position.set(LANE, 0, vz); verde.g.rotation.y = 0;                                       // muso verso -z (la rotonda)
  // l'auto di Alex mette la freccia per bene (destra): spec.verdeFreccia = 'dx' | null
  const T = (t) => ((t % P) + P) % P;
  function update(t, tau) {
    if (!spec.camFrames) aim(camera, spec.cam || CAM);
    const f = Math.round(t * 30);
    const sv = spec.giallaFrames ? spec.giallaFrames[Math.min(spec.giallaFrames.length - 1, f)] : (spec.giallaS ?? 30);
    const { p, dir } = lungo(sv);
    gialla.g.position.set(p[0], 0, p[1]);
    gialla.g.rotation.y = dir + Math.PI;                                                           // il muso (-z) nel verso del moto
    if (spec.suv) {
      const s2 = spec.suvFrames ? spec.suvFrames[Math.min(spec.suvFrames.length - 1, f)] : (spec.suvS ?? 30);
      const q = lungo(s2);
      nero.g.position.set(q.p[0], 0, q.p[1]); nero.g.rotation.y = q.dir + Math.PI;
    }
    const on = spec.verdeFreccia && (Math.floor(tau * 2) % 2 === 0);
    for (const n2 of ['sx', 'dx']) for (const m of verde.frecce[n2]) m.material.color.set(on && spec.verdeFreccia === n2 ? '#ffb030' : '#7a3c10');
  }
  return { scene, camera, anchors: { gialla: gialla.g.position, verde: verde.g.position, suv: nero.g.position }, update,
    post: { fogColor: [0.86, 0.9, 0.95], fogNear: 60, fogFar: 260, fogSteps: 4, fogMax: 0.3, sat: 1.05, ditherBias: 0.5 } };
}
