// VICOLO DEL PAESE (prova NPC + Alex, 7/12): via dritta in sampietrini, case a schiera con la porta di casa
// (dove abitano gli NPC), zoccoli di travertino, finestre e persiane della libreria, balconi con gerani,
// lampione, vasi di geranio e basilico (oggetti della libreria come cartoline 2D), marciapiede lastricato.
// Camera FISSA di lato alla via (i personaggi 2D camminano su z = 0); il Python ricalcola la stessa proiezione
// da spec.cam = {eye, target, fov}. Unità: metri.
import * as THREE from '../vendor/three/three.module.js';
import { color } from '../lib/kit.js';
import { matTex } from '../lib/library.js';

const TILE = 1.2;
function worldUV(geo) {
  geo = geo.index ? geo.toNonIndexed() : geo;
  geo.computeVertexNormals();
  const p = geo.attributes.position, n = geo.attributes.normal, uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) {
    const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i));
    let u, v;
    if (ay >= ax && ay >= az) { u = p.getX(i); v = p.getZ(i); }
    else if (ax >= az) { u = p.getZ(i); v = p.getY(i); }
    else { u = p.getX(i); v = p.getY(i); }
    uv[i * 2] = u / TILE; uv[i * 2 + 1] = v / TILE;
  }
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  return geo;
}

export const CAM = { eye: [-0.3, 1.6, 6.0], target: [-0.3, 1.45, 0], fov: 50, vx: 0.6 };

export async function create(spec, { W, H }) {
  const C = spec.cam || CAM;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(C.fov, W / H, 0.1, 400);
  camera.position.set(...C.eye); camera.lookAt(...C.target);
  scene.add(camera);
  const surf = (o) => new THREE.MeshLambertMaterial(o);
  const LT = spec.light || null;
  scene.add(LT ? new THREE.HemisphereLight(new THREE.Color(LT.hemi_sky), new THREE.Color(LT.hemi_ground), LT.hemi_i)
    : new THREE.HemisphereLight(0xdff2ff, 0x8a6a50, 1.2));
  const sun = LT ? new THREE.DirectionalLight(new THREE.Color(LT.sun), LT.sun_i) : new THREE.DirectionalLight(0xfff0d8, 2.3);
  if (LT) { const e = LT.elev * Math.PI / 180; sun.position.set(-Math.abs(LT.side || 1) * 20 * Math.cos(e), 3 + 40 * Math.sin(e), 18 * Math.cos(e) + 6); }
  else sun.position.set(-14, 22, 12);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0006;
  Object.assign(sun.shadow.camera, { left: -20, right: 20, top: 20, bottom: -20, near: 1, far: 90 });
  scene.add(sun, sun.target);

  const M = {};
  for (const n of ['sampietrini', 'lastricato', 'travertino', 'marmo', 'intonaco_ocra', 'intonaco_rosa', 'intonaco_giallo',
    'intonaco_bianco', 'pietra_a_vista', 'cotto', 'parquet', 'tufo']) M[n] = surf({ map: await matTex(n, [1, 1], { soft: 0.45 }) });
  const WIN = {};
  for (const n of ['finestra_vetro', 'finestra_tende_chiuse', 'finestra_tende_aperte', 'persiana', 'persiana_chiusa'])
    WIN[n] = await matTex(n, [1, 1], { group: 'windows' });
  const PROP = {};
  for (const n of ['vaso_geranio', 'vaso_basilico', 'lanterna_muro', 'balcone_gerani']) {
    const t = await matTex(n, [1, 1], { group: 'props' }); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
    PROP[n] = new THREE.MeshLambertMaterial({ map: t, transparent: true, alphaTest: 0.5, side: THREE.DoubleSide });
  }

  const put = (geo, mat, x = 0, y = 0, z = 0) => {
    geo.translate(x, y, z);
    const m = new THREE.Mesh(worldUV(geo), mat); m.castShadow = m.receiveShadow = true; scene.add(m); return m;
  };
  const box = (w, h, d, mat, x, y, z) => put(new THREE.BoxGeometry(w, h, d), mat, x, y + h / 2, z);
  const plane = (w, h, mat, x, y, z) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat); m.position.set(x, y, z); scene.add(m); return m; };
  const card = (name, h, x, y, z) => {                                  // oggetto della libreria come cartolina verticale
    const img = PROP[name].map.image, w = h * img.width / img.height;
    const m = plane(w, h, PROP[name], x, y + h / 2, z); m.castShadow = true; return m;
  };

  // ---------------- suolo: via in sampietrini, marciapiede lastricato con cordolo di travertino
  box(80, 0.2, 40, M.sampietrini, 0, -0.2, 4);
  box(80, 0.14, 2.2, M.lastricato, 0, 0, -3.1);
  box(80, 0.16, 0.25, M.travertino, 0, 0, -1.95);

  // ---------------- case a schiera (facciata a z = -4.2, verso la camera)
  const roof = color('#ae5835'), iron = color('#202755'), wood = color('#5a2e1c'), leaves = color('#367331'),
    flowers = color('#d23424');
  const ZF = -4.2;
  function casa(x0, w, h, wall, { cols = 2, door = 0, base = 'travertino', balcony = false, shop = false } = {}) {
    const cx = x0 + w / 2;
    box(w, h, 7, M[wall], cx, 0, ZF - 3.5);
    box(w + 0.02, 0.9, 7.04, M[base], cx, 0, ZF - 3.5);                        // zoccolo
    box(w + 0.3, 0.25, 7.3, M.travertino, cx, h, ZF - 3.5);                    // cornicione
    box(w + 0.3, 0.35, 0.5, M.cotto, cx, h + 0.25, ZF - 0.05);                  // gronda in coppi
    // porta di casa (legno), architrave di marmo, gradino
    const dx = cx + door;
    box(1.15, 2.25, 0.08, M.parquet, dx, 0.14, ZF + 0.02);
    box(1.5, 0.18, 0.14, M.marmo, dx, 2.39, ZF + 0.04);
    box(1.6, 0.14, 0.5, M.marmo, dx, 0.14, ZF + 0.25);
    put(new THREE.SphereGeometry(0.05, 6, 4), color('#e0a81c'), dx + 0.38, 1.2, ZF + 0.09);  // pomello
    // finestre ai piani (libreria): persiane aperte o chiuse, tende
    const floors = Math.max(1, Math.floor((h - 2.8) / 2.6));
    for (let f = 0; f < floors; f++) for (let c = 0; c < cols; c++) {
      const s = (c - (cols - 1) / 2) * (w / cols), y = 3.3 + f * 2.6, px = cx + s;
      const hh = Math.abs(Math.sin(px * 12.9898 + y * 3.7) * 43758.5453) % 1;
      const kind = hh < 0.25 ? 'persiana_chiusa' : hh < 0.55 ? 'finestra_tende_chiuse' : hh < 0.8 ? 'finestra_tende_aperte' : 'finestra_vetro';
      plane(0.85, 1.35, surf({ map: WIN[kind] }), px, y + 0.68, ZF + 0.03);
      box(1.05, 0.08, 0.16, M.travertino, px, y - 0.06, ZF + 0.06);            // davanzale
      if (kind !== 'persiana_chiusa') for (const sd of [-1, 1]) plane(0.42, 1.35, surf({ map: WIN.persiana }), px + sd * 0.66, y + 0.68, ZF + 0.04);
      if (balcony && f === 0 && c === 0) {
        box(1.5, 0.1, 0.6, M.marmo, px, y - 0.12, ZF + 0.3);
        for (let k = -3; k <= 3; k++) box(0.03, 0.7, 0.03, iron, px + k * 0.22, y - 0.02, ZF + 0.58);
        box(1.5, 0.04, 0.04, iron, px, y + 0.68, ZF + 0.58);
        box(1.3, 0.2, 0.2, leaves, px, y + 0.7, ZF + 0.45);
        for (let k = -2; k <= 2; k++) box(0.12, 0.12, 0.12, flowers, px + k * 0.27, y + 0.88, ZF + 0.5);
      }
    }
    if (shop) {                                                                 // vetrina della bottega al piano terra
      plane(1.6, 1.6, surf({ map: WIN.finestra_vetro }), cx - door, 1.25 + 0.8, ZF + 0.03);
      box(2.0, 0.12, 0.6, color('#2c7a44'), cx - door, 2.95, ZF + 0.3);         // tenda verde
    }
    return { cx, dx };
  }
  const C1 = casa(-11.4, 4.2, 7.6, 'intonaco_rosa', { cols: 2, door: 0.6, balcony: true });
  const C2 = casa(-7.2, 3.8, 6.6, 'intonaco_ocra', { cols: 2, door: -0.6 });
  const C3 = casa(-3.4, 4.6, 8.2, 'intonaco_giallo', { cols: 2, door: 1.0, shop: true, balcony: true });
  const C4 = casa(1.2, 3.6, 6.8, 'pietra_a_vista', { cols: 1, door: -0.4, base: 'tufo' });
  const C5 = casa(4.8, 4.2, 7.4, 'intonaco_bianco', { cols: 2, door: 0.5, balcony: true });
  const C6 = casa(9.0, 4.0, 6.4, 'intonaco_ocra', { cols: 2, door: -0.5 });

  // ---------------- oggetti della libreria: vasi accanto alle porte, lanterne a muro
  const vasi = [[C1.dx + 0.95, 'vaso_geranio'], [C2.dx - 0.9, 'vaso_basilico'], [C3.dx + 0.95, 'vaso_geranio'],
    [C4.dx - 0.9, 'vaso_geranio'], [C5.dx + 0.9, 'vaso_basilico'], [C6.dx - 0.9, 'vaso_geranio']];
  for (const [x, n] of vasi) card(n, 0.62, x, 0.14, ZF + 0.35);
  for (const c of [C2, C4, C6]) card('lanterna_muro', 0.5, c.dx + 0.9, 2.3, ZF + 0.06);

  // ---------------- lampione in ghisa sul marciapiede
  const glass = new THREE.MeshLambertMaterial({ color: new THREE.Color('#d1c9cb') });
  for (const lx of [-2.6, 7.4]) {
    put(new THREE.CylinderGeometry(0.16, 0.2, 0.4, 8), iron, lx, 0.34, -2.6);
    put(new THREE.CylinderGeometry(0.06, 0.08, 3.4, 6), iron, lx, 1.9, -2.6);
    put(new THREE.CylinderGeometry(0.16, 0.24, 0.45, 6), glass, lx, 3.8, -2.6);
    put(new THREE.CylinderGeometry(0.02, 0.3, 0.28, 6), iron, lx, 4.15, -2.6);
  }
  // panchina di legno (dove si siede il nonno, un giorno)
  box(1.6, 0.08, 0.45, wood, -5.0, 0.48, -2.7); box(1.6, 0.4, 0.06, wood, -5.0, 0.56, -2.92);
  for (const s of [-0.7, 0.7]) box(0.06, 0.48, 0.4, iron, -5.0 + s, 0.14, -2.7);

  const vx = C.vx || 0;                                  // carrello laterale (m/s), stessa formula nel Python
  function update(t) {
    camera.position.set(C.eye[0] + vx * t, C.eye[1], C.eye[2]);
    camera.lookAt(C.target[0] + vx * t, C.target[1], C.target[2]);
  }
  return {
    scene, camera, ownsLight: !!LT,
    post: { fogColor: [0.72, 0.87, 0.94], fogNear: 30, fogFar: 260, fogSteps: 4, fogMax: 0.5, sat: 1.1, ditherBias: 0.55, dither: 1.0 },
    update,
  };
}
