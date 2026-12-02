// PIAZZETTA DI PROVA della libreria: tutto low poly 3D, rivestito con i materiali di assets/ (engine/library.py).
// Fontana ottagonale (travertino, bordo di marmo, acqua "fontana" animata), palazzi in intonaco ocra/rosa/giallo/bianco,
// mattoni, pietra a vista, zoccoli di travertino, selciato di sampietrini, lastricato attorno alla fontana,
// dehors in cotto con tavolini in maiolica, portone in parquet, parapetto in tufo sul mare ("mare" animato).
// Cielo e nuvole NON sono qui: li mette il montaggio dalla libreria (world3d.sky, colore chiave).
// Camera: arco avanti e indietro attorno alla fontana, loop esatto di P secondi.
import * as THREE from '../vendor/three/three.module.js';
import { toon } from '../lib/pixel.js';
import { color } from '../lib/kit.js';
import { matTex, waterTex } from '../lib/library.js';

const TILE = 1.2;                                   // metri coperti da un quadrotto 32x32 (circa 1 texel = 1 pixel a 10 m)

// UV "a scatola" in metri: ogni faccia prende le due coordinate del mondo perpendicolari alla sua normale,
// così la grana ha la stessa densità su tutte le superfici e i pezzi vicini si raccordano.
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

export async function create(spec, { W, H }) {
  const P = spec.loop_period || 5;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(58, W / H, 0.1, 800);
  scene.add(camera);
  scene.add(new THREE.HemisphereLight(0xdff2ff, 0x8a6a50, 1.2));
  const sun = new THREE.DirectionalLight(0xfff0d8, 2.3);
  sun.position.set(-14, 22, 10); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0006;
  Object.assign(sun.shadow.camera, { left: -26, right: 26, top: 26, bottom: -26, near: 1, far: 80 });
  scene.add(sun, sun.target);

  const M = {};
  for (const n of ['sampietrini', 'lastricato', 'travertino', 'marmo', 'intonaco_ocra', 'intonaco_rosa', 'intonaco_giallo',
    'intonaco_bianco', 'mattoni', 'pietra_a_vista', 'tufo', 'cotto', 'maiolica', 'parquet']) M[n] = toon({ map: await matTex(n) });
  const fontana = await waterTex('fontana'), mare = await waterTex('mare', [1, 1], 1.25);
  M.fontana = toon({ map: fontana.tex }); M.mare = toon({ map: mare.tex });

  const put = (geo, mat, x = 0, y = 0, z = 0, ry = 0) => {
    if (ry) geo.rotateY(ry);
    geo.translate(x, y, z);
    const m = new THREE.Mesh(worldUV(geo), mat); m.castShadow = m.receiveShadow = true; scene.add(m); return m;
  };
  const box = (w, h, d, mat, x, y, z, ry = 0) => put(new THREE.BoxGeometry(w, h, d), mat, x, y + h / 2, z, ry);
  const oct = (r, h, mat, x, y, z, seg = 8) => put(new THREE.CylinderGeometry(r, r, h, seg), mat, x, y + h / 2, z);

  // ---------------- suolo: selciato, lastricato attorno alla fontana, mare oltre il parapetto
  put(new THREE.BoxGeometry(60, 0.2, 60), M.sampietrini, 0, -0.1, 0);
  oct(4.6, 0.18, M.lastricato, 0, 0, 0);
  const sea = put(new THREE.BoxGeometry(300, 0.1, 300), M.mare, -160, -2.2, 0);
  sea.receiveShadow = false;
  // ---------------- fontana ottagonale
  oct(2.7, 0.75, M.travertino, 0, 0.18, 0);
  oct(2.85, 0.14, M.marmo, 0, 0.93, 0);
  put(new THREE.CylinderGeometry(2.45, 2.45, 0.02, 8), M.fontana, 0, 1.08, 0);
  oct(0.35, 1.9, M.marmo, 0, 0.9, 0);
  oct(0.95, 0.22, M.marmo, 0, 2.6, 0, 12);
  put(new THREE.CylinderGeometry(0.8, 0.8, 0.02, 12), M.fontana, 0, 2.83, 0);
  oct(0.22, 0.5, M.marmo, 0, 2.82, 0, 8);
  // ---------------- palazzi attorno (facciate verso la fontana)
  const winDark = color('#3e171e'), shutter = color('#367331'), iron = color('#202755'), roof = color('#ae5835'),
    flowers = color('#d23424'), leaves = color('#367331');
  function building(w, h, d, wall, x, z, ry, { floors = 3, cols = 3, base = 'travertino', balcony = true } = {}) {
    const g = new THREE.Group();
    const fx = Math.sin(ry), fz = Math.cos(ry);                        // la facciata guarda verso +z ruotato di ry
    box(w, h, d, M[wall], x, 0, z, ry);
    box(w + 0.1, 1.1, d + 0.1, M[base], x, 0, z, ry);                 // zoccolo
    box(w + 0.4, 0.3, d + 0.4, roof, x, h, z, ry);                    // cornicione
    const prism = new THREE.CylinderGeometry(0.01, (d + 0.4) * 0.62, 1.6, 4, 1); prism.rotateY(Math.PI / 4); prism.scale(w / d * 0.9, 1, 1);
    put(prism, roof, x, h + 0.3 + 0.8, z, ry);
    const ux = Math.cos(ry), uz = -Math.sin(ry);
    for (let f = 0; f < floors; f++) for (let c = 0; c < cols; c++) {
      const s = (c - (cols - 1) / 2) * (w / cols), y = 2.2 + f * (h - 2.6) / floors;
      const px = x + ux * s + fx * (d / 2 + 0.05), pz = z + uz * s + fz * (d / 2 + 0.05);
      box(0.9, 1.4, 0.1, winDark, px, y, pz, ry);
      box(0.35, 1.5, 0.12, shutter, px - ux * 0.65, y - 0.05, pz - uz * 0.65, ry);
      box(0.35, 1.5, 0.12, shutter, px + ux * 0.65, y - 0.05, pz + uz * 0.65, ry);
      if (balcony && f === 1) {
        box(1.6, 0.12, 0.7, M.marmo, px + fx * 0.3, y - 0.12, pz + fz * 0.3, ry);
        box(1.6, 0.6, 0.06, iron, px + fx * 0.62, y, pz + fz * 0.62, ry);
        box(1.4, 0.25, 0.25, leaves, px + fx * 0.45, y + 0.6, pz + fz * 0.45, ry);
        for (let k = -2; k <= 2; k++) box(0.15, 0.15, 0.15, flowers, px + ux * k * 0.3 + fx * 0.5, y + 0.85, pz + uz * k * 0.3 + fz * 0.5, ry);
      }
    }
    return g;
  }
  building(10, 9, 6, 'intonaco_ocra', 0, -13, 0, { floors: 3, cols: 4 });
  building(7, 11, 6, 'intonaco_rosa', -9, -11.5, 0.35, { floors: 4, cols: 2 });
  building(8, 8, 6, 'intonaco_giallo', 9.5, -11.5, -0.35, { floors: 3, cols: 3 });
  building(6, 7, 8, 'mattoni', 13, -2, -Math.PI / 2, { floors: 2, cols: 2, base: 'pietra_a_vista', balcony: false });
  building(7, 9, 7, 'intonaco_bianco', 15, 10, -Math.PI / 2 - 0.3, { floors: 3, cols: 2 });
  building(5, 6, 6, 'pietra_a_vista', -12, -4, Math.PI / 2, { floors: 2, cols: 1, base: 'tufo', balcony: false });
  // portone in legno (parquet) nel palazzo ocra e gradini di marmo
  box(1.8, 2.6, 0.12, M.parquet, 0, 0, -9.93);
  box(3, 0.18, 0.8, M.marmo, 0, 0, -9.5); box(3, 0.18, 0.5, M.marmo, 0, 0.18, -9.7);
  // parapetto di tufo verso il mare (lato sinistro)
  for (let z = -1; z <= 14; z += 3) box(0.6, 1.0, 3, M.tufo, -10.5, 0, z);
  // ---------------- dehors del bar: pedana di cotto, tavolini con piano in maiolica, sedie
  box(6.5, 0.15, 4.5, M.cotto, 7.5, 0, 3);
  for (const [tx, tz] of [[6, 2.2], [9, 3.8]]) {
    put(new THREE.CylinderGeometry(0.07, 0.07, 0.72, 6), iron, tx, 0.15 + 0.36, tz);
    put(new THREE.CylinderGeometry(0.42, 0.42, 0.06, 8), M.maiolica, tx, 0.9, tz);
    put(new THREE.CylinderGeometry(0.3, 0.3, 0.04, 8), iron, tx, 0.17, tz);
    for (const s of [-1, 1]) {
      box(0.45, 0.06, 0.45, M.parquet, tx + s * 0.75, 0.6, tz);
      box(0.05, 0.45, 0.45, M.parquet, tx + s * 0.97, 0.66, tz);
      for (const [ax, az] of [[-0.18, -0.18], [0.18, -0.18], [-0.18, 0.18], [0.18, 0.18]]) box(0.05, 0.45, 0.05, iron, tx + s * 0.75 + ax, 0.15, tz + az);
    }
  }
  // ---------------- lampioni in ghisa (low poly)
  const glass = new THREE.MeshBasicMaterial({ color: new THREE.Color('#fceb7d') });
  for (const [lx, lz] of [[-5.5, -5], [5, -6], [-4, -8]]) {
    put(new THREE.CylinderGeometry(0.28, 0.34, 0.5, 8), iron, lx, 0.25, lz);
    put(new THREE.CylinderGeometry(0.09, 0.12, 3.6, 6), iron, lx, 2.3, lz);
    put(new THREE.CylinderGeometry(0.22, 0.32, 0.55, 6), glass, lx, 4.35, lz);
    put(new THREE.CylinderGeometry(0.02, 0.38, 0.35, 6), iron, lx, 4.8, lz);
  }

  const T = (t) => ((t % P) + P) % P;
  function update(t, tau) {
    const tt = T(tau);
    fontana.set(tt); mare.set(tt);
    const k = Math.sin(2 * Math.PI * tt / P);
    const th = 0.25 + 0.65 * k, R = 14.5 - 1.6 * Math.cos(2 * Math.PI * tt / P);
    camera.position.set(-R * Math.sin(th), 4.2 + 0.6 * Math.cos(2 * Math.PI * tt / P), R * Math.cos(th));
    camera.lookAt(-3 * Math.max(0, -k), 3.4, -1);
  }
  const anchors = { fountain: new THREE.Vector3(0, 3.2, 0) };
  return {
    scene, camera, anchors,
    post: { fogColor: [0.72, 0.87, 0.94], fogNear: 30, fogFar: 260, fogSteps: 4, fogMax: 0.5, sat: 1.1, ditherBias: 0.55, dither: 1.0 },
    update,
  };
}
