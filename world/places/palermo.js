// PORTO DI PALERMO, anno 1646 (video Santa Lucia: la nave del grano). Banchina di pietra (y = 0, i personaggi),
// mare dietro, una nave a vela che arriva (spec.nave = [{t, x}]), mucchio di sacchi di grano (Lucia spunta da uno),
// sullo sfondo la citta' con cupole rosse e il grande monte sul mare a sinistra.
// spec.lucia = [{t, x, a, z}], spec.punti = {nome: [x, y, z]}.
import { skyDome, cloud, cloudBand, toon, hash, pixelTexture, smooth } from '../lib/pixel.js';
import { color, shadowy } from '../lib/kit.js';
import { orbitTrack, applyOrbit } from '../lib/orbitcam.js';
import { walker } from '../lib/people.js';

export const QUAY = { edge: -2.0, h: 1.3 };            // bordo della banchina (z) e altezza sul mare
export const SACKS = { x: -2.6, z: -0.6 };              // mucchio di sacchi
export const LUCIA_SACK = { x: -1.2, z: 0.2, h: 1.05 }; // il sacco da cui spunta Lucia

export async function create(spec, { THREE, W, H }) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, W / H, 0.5, 1500);
  const sky = skyDome('azzurro', { sunDir: new THREE.Vector3(0, -1, 0), hor: 0.95, top: 0.45 });
  sky.userData.noNormals = true; scene.add(sky);
  scene.add(new THREE.HemisphereLight(0xdcefff, 0xc8a888, 1.75));     // ombre chiare
  const sun = new THREE.DirectionalLight(0xfff0d0, 1.35);
  sun.position.set(-50, 70, 60); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -40, right: 40, top: 30, bottom: -30, near: 1, far: 300 });
  scene.add(sun);
  const basic = c => new THREE.MeshBasicMaterial({ color: new THREE.Color(c) });
  const box = (w, h, d, m, x, y, z, p = scene) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); p.add(o); return o; };
  const cyl = (r0, r1, h, m, x, y, z, seg = 8, p = scene) => { const o = new THREE.Mesh(new THREE.CylinderGeometry(r0, r1, h, seg), m); o.position.set(x, y, z); p.add(o); return o; };

  // ---- banchina di pietra (lastre) e bordo
  const slab = pixelTexture(32, (x, y) => {
    const gap = (y % 10 === 0) || ((x + (Math.floor(y / 10) % 2) * 9) % 18 === 0);
    return gap ? ['pietra', 0.35] : ['pietra', 0.66 + 0.1 * hash(Math.floor(x / 18), Math.floor(y / 10), 3) + (hash(x, y, 4) > 0.93 ? -0.1 : 0)];
  });
  slab.repeat.set(40, 12);
  const quay = new THREE.Mesh(new THREE.PlaneGeometry(200, 50), toon({ map: slab }));
  quay.rotation.x = -Math.PI / 2; quay.position.set(0, 0, QUAY.edge + 25); quay.receiveShadow = true; scene.add(quay);
  box(200, QUAY.h, 0.6, color('#94705e'), 0, -QUAY.h / 2, QUAY.edge + 0.3);
  box(200, 0.2, 0.8, color('#d4b498'), 0, -0.1, QUAY.edge + 0.4);
  for (let i = 0; i < 9; i++) cyl(0.22, 0.28, 0.6, color('#3a3440'), -16 + i * 4.2, 0.3, QUAY.edge + 0.6);   // bitte

  // ---- mare (onde a strisce) fino all'orizzonte
  const seaT = pixelTexture(32, (x, y) => ['azzurro', 0.45 + 0.18 * smooth(x, y * 3, 8, 5) + ((y % 8 === 0 && hash(x >> 2, y, 6) > 0.6) ? 0.3 : 0)]);
  seaT.repeat.set(60, 60);
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(2800, 1400), toon({ map: seaT }));
  sea.rotation.x = -Math.PI / 2; sea.position.set(0, -QUAY.h, QUAY.edge - 700); scene.add(sea);

  // ---- citta' lontana (case chiare, cupole rosse, campanili) e il grande monte a sinistra
  const town = ['#f4e1cd', '#feebb9', '#ecac7e', '#f9d180', '#f1d3b5'];
  for (let i = 0; i < 26; i++) {
    const x = -20 + i * 7 + hash(i, 1, 5) * 3, h = 5 + hash(i, 2, 5) * 8, z = -300 - hash(i, 3, 5) * 25;
    box(6.5, h, 6, color(town[i % town.length]), x, h / 2 - QUAY.h, z);
    if (i % 4 === 1) { const d = new THREE.Mesh(new THREE.SphereGeometry(2.4, 10, 5, 0, Math.PI * 2, 0, Math.PI / 2), color('#d23424')); d.position.set(x, h - QUAY.h, z); scene.add(d); }
    if (i % 7 === 3) box(2.2, h + 9, 2.2, color('#d4b498'), x + 2, (h + 9) / 2 - QUAY.h, z + 2);
  }
  const rockM = [color('#b8927a'), color('#a86462'), color('#94705e')], scrub = color('#6e8c30');
  for (let i = 0; i < 9; i++) {                                                     // il monte: massiccio lungo e roccioso
    const r = 26 + hash(i, 1, 12) * 22;
    const m = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 0), rockM[i % 3]);
    m.scale.set(1.6, 0.42 + hash(i, 2, 12) * 0.2, 0.6); m.rotation.y = i * 0.7;
    m.position.set(-260 + i * 24, -QUAY.h - 4, -460 - hash(i, 3, 12) * 30); scene.add(m);
    if (i % 2) { const g = new THREE.Mesh(new THREE.IcosahedronGeometry(r * 0.5, 0), scrub); g.scale.set(1.6, 0.4, 0.7); g.position.set(m.position.x + 6, -QUAY.h + 2, m.position.z + 18); scene.add(g); }
  }

  // ---- nave a vela (scafo, castello di poppa, albero, vela gonfia, bandiera)
  const ship = new THREE.Group(); scene.add(ship);
  const hull = box(9, 1.8, 3.2, color('#6e3420'), 0, -QUAY.h + 0.6, 0, ship);
  box(9.2, 0.3, 3.3, color('#ad6434'), 0, -QUAY.h + 1.55, 0, ship);
  box(2.6, 1.4, 3.0, color('#8e4a28'), -3.4, -QUAY.h + 2.2, 0, ship);
  const bow = new THREE.Mesh(new THREE.ConeGeometry(1.6, 2.6, 4), color('#6e3420'));
  bow.rotation.z = -Math.PI / 2; bow.rotation.x = Math.PI / 4; bow.position.set(5.6, -QUAY.h + 0.75, 0); ship.add(bow);
  cyl(0.15, 0.18, 9, color('#4e2218'), 0.6, -QUAY.h + 6, 0, 6, ship);
  const sailT = pixelTexture(16, (x, y) => (Math.floor(x / 4) % 2 ? ['pomodoro', 0.45] : ['limone', 0.65]));
  const sail = box(4.6, 4.2, 0.5, toon({ map: sailT }), 0.6, -QUAY.h + 6.4, 0.35, ship);
  sail.scale.z = 1.0;
  box(4.9, 0.18, 0.2, color('#4e2218'), 0.6, -QUAY.h + 8.6, 0.1, ship);
  box(4.9, 0.18, 0.2, color('#4e2218'), 0.6, -QUAY.h + 4.2, 0.1, ship);
  box(1.1, 0.7, 0.05, color('#d23424'), 1.2, -QUAY.h + 10.2, 0, ship);
  for (let k = 0; k < 4; k++) box(0.7, 0.55, 0.7, color('#e4c89c'), -1.5 + k * 0.9, -QUAY.h + 1.95, 0.6 - (k % 2) * 1.1, ship);  // sacchi a bordo
  const sailors = [];
  for (let k = 0; k < 2; k++) { const w = walker(60 + k, 0.8); w.position.set(-1.8 + k * 3.2, -QUAY.h + 1.7, 0.4); ship.add(w); sailors.push(w); }
  const flagM = ['#d23424', '#f4dc3c', '#336ba3', '#fff6ec', '#4c923e'].map(c => color(c));
  for (let k = 0; k < 9; k++) {                                                                  // bandierine dalla cima
    const f = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.45, 3), flagM[k % 5]);
    f.rotation.z = Math.PI; f.position.set(0.6 + (k + 1) * 0.52, -QUAY.h + 10.0 - (k + 1) * 0.72, 0); ship.add(f);
  }
  ship.position.set(4, 0, -20);
  const boatC = [['#336ba3', '#f4dc3c'], ['#d23424', '#fff6ec'], ['#26797d', '#f05a34']];
  for (let k = 0; k < 3; k++) {                                                                  // barchette colorate ormeggiate
    const b = new THREE.Group(); b.position.set(-12 + k * 3.4, -QUAY.h + 0.25, QUAY.edge - 1.6 - (k % 2) * 0.8); scene.add(b);
    box(2.6, 0.5, 1.0, color(boatC[k][0]), 0, 0, 0, b); box(2.7, 0.14, 1.06, color(boatC[k][1]), 0, 0.3, 0, b);
    const tip = new THREE.Mesh(new THREE.ConeGeometry(0.5, 0.8, 4), color(boatC[k][0])); tip.rotation.z = -Math.PI / 2; tip.position.set(1.65, 0.05, 0); b.add(tip);
  }
  const fruitM = [color('#f05a34'), color('#f4dc3c')];
  for (let k = 0; k < 3; k++) {                                                                  // cassette di arance e limoni
    const x = 2.2 + k * 0.9;
    box(0.8, 0.35, 0.6, color('#c98446'), x, 0.18, -1.1, scene);
    for (let r = 0; r < 6; r++) { const f = new THREE.Mesh(new THREE.DodecahedronGeometry(0.12, 0), fruitM[(k + (r > 2 ? 1 : 0)) % 2]); f.position.set(x - 0.25 + (r % 3) * 0.25, 0.42, -1.25 + Math.floor(r / 3) * 0.28); scene.add(f); }
  }

  // ---- mucchio di sacchi di grano sulla banchina (+ il sacco di Lucia, + una ciotola di cuccia')
  const sackM = color('#e4c89c'), sackM2 = color('#ccaa7e');
  const sack = (x, y, z, r, i) => {
    const s = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 1.0, 8), i % 2 ? sackM2 : sackM);
    s.rotation.z = Math.PI / 2; s.rotation.y = r; s.position.set(x, y + 0.42, z); scene.add(s);
    for (const e of [-0.5, 0.5]) { const k = cyl(0.12, 0.2, 0.22, color('#a8826e'), x + e * 1.08 * Math.cos(r), y + 0.42, z - e * 1.08 * Math.sin(r), 6); k.rotation.z = Math.PI / 2; k.rotation.y = r; }
  };
  const S0 = SACKS;
  [[0, 0, 0], [-1.3, 0, 0.1], [-2.6, 0, -0.1], [-0.65, 0.78, 0], [-1.95, 0.78, 0], [-1.3, 1.56, 0]]
    .forEach(([dx, dy, dz], i) => sack(S0.x + dx, dy, S0.z + dz, 0.08 * (i % 3 - 1), i));
  const ls = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.7, LUCIA_SACK.h, 10), sackM);
  ls.position.set(LUCIA_SACK.x, LUCIA_SACK.h / 2, LUCIA_SACK.z); scene.add(ls);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.55, 0.08, 4, 12), color('#ccaa7e'));
  rim.rotation.x = Math.PI / 2; rim.position.set(LUCIA_SACK.x, LUCIA_SACK.h, LUCIA_SACK.z); scene.add(rim);
  const grain = new THREE.Mesh(new THREE.CircleGeometry(0.5, 12), color('#f4dc3c'));
  grain.rotation.x = -Math.PI / 2; grain.position.set(LUCIA_SACK.x, LUCIA_SACK.h - 0.05, LUCIA_SACK.z); scene.add(grain);
  for (let i = 0; i < 3; i++) box(1.0, 0.8, 1.0, color('#8e4a28'), 5.5 + i * 1.1, 0.4 + (i === 1 ? 0.8 : 0), -0.6 - (i === 1 ? 0.0 : 0)).rotation.y = i * 0.2;  // casse
  cyl(0.45, 0.35, 0.3, color('#cc7c56'), -6.2, 0.15, 0.4, 10);                                // ciotola di cuccia'
  const cu = new THREE.Mesh(new THREE.CircleGeometry(0.4, 10), color('#f2dcb6')); cu.rotation.x = -Math.PI / 2; cu.position.set(-6.2, 0.31, 0.4); scene.add(cu);

  // ---- ombra di Lucia e nuvole
  const lShadow = new THREE.Mesh(new THREE.CircleGeometry(0.5, 16), basic('#94705e'));
  lShadow.rotation.x = -Math.PI / 2; lShadow.userData.noNormals = true; scene.add(lShadow);
  shadowy(scene);
  quay.castShadow = false; sea.castShadow = false; sea.receiveShadow = false;
  for (let k = 0; k < 5; k++) { const c = cloud(THREE, 60 + k * 10, 14, 'bianco', k + 31, 0.75); c.position.set(-180 + k * 90, 55 + (k % 2) * 16, -300); scene.add(c); }
  const clouds = cloudBand(THREE, scene, { seed: 51, y: 18 });
  // 12/12: chicche sulla banchina: cima arrotolata, lampione
  const rope = new THREE.Mesh(new THREE.TorusGeometry(0.4, 0.13, 5, 12), color('#d0af90')); rope.rotation.x = -Math.PI / 2; rope.position.set(7.5, 0.1, -0.9); scene.add(rope);
  cyl(0.07, 0.09, 3.6, color('#2a1c20'), 9.2, 1.8, -0.6);
  box(0.5, 0.6, 0.5, basic('#fceb7d'), 9.2, 3.8, -0.6); box(0.7, 0.12, 0.7, color('#2a1c20'), 9.2, 4.15, -0.6);

  const track = orbitTrack(spec.camera || [{ t: 0, target: [0, 4.6, 0], dist: 75, pitch: 3, yaw: 0, mm: 120 }]);
  const keys = (list, t, key) => {
    if (!list || !list.length) return 0;
    if (t <= list[0].t) return list[0][key] ?? 0;
    for (let i = 0; i < list.length - 1; i++) if (t <= list[i + 1].t) {
      const u = (t - list[i].t) / (list[i + 1].t - list[i].t); return (list[i][key] ?? 0) + ((list[i + 1][key] ?? 0) - (list[i][key] ?? 0)) * u;
    }
    return list[list.length - 1][key] ?? 0;
  };
  const vtmp = new THREE.Vector3();
  let lx = 0, la = 0, lz = 0;
  return {
    scene, camera,
    post: Object.assign({ fogColor: [0.75, 0.86, 0.95], fogNear: 90, fogFar: 500, fogSteps: 4, fogMax: 0.45,
                          sat: 1.2, ditherBias: 0.55, dither: 1.0 }, spec.post || {}),
    update(t) {
      clouds(t);
      lx = keys(spec.lucia, t, 'x'); la = keys(spec.lucia, t, 'a'); lz = keys(spec.lucia, t, 'z');
      const nx = keys(spec.nave, t, 'x');
      ship.position.x = nx; ship.position.y = 0.7 + 0.12 * Math.sin(t * 2 * Math.PI / 2.5);
      ship.rotation.z = 0.025 * Math.sin(t * 2 * Math.PI / 3);
      sailors.forEach((w, k) => { w.userData.animate(0.25 * Math.sin(t * 3 + k)); });
      lShadow.position.set(lx, 0.02, lz); lShadow.visible = la < 0.5 && lz > 0.6;
      applyOrbit(camera, track(t));
    },
    anchors() {
      const out = {};
      const pts = Object.assign({ piedi: [lx, la, lz], sacco: [LUCIA_SACK.x, LUCIA_SACK.h, LUCIA_SACK.z],
                                  sacchi_sx: [S0.x - 3.2, 0, S0.z], cuccia: [-6.2, 0.3, 0.4],
                                  nave: [ship.position.x, 2, -20] }, spec.punti || {});
      for (const [k, p] of Object.entries(pts)) {
        vtmp.set(...p).project(camera);
        out[k] = [(vtmp.x + 1) / 2 * W, (1 - vtmp.y) / 2 * H, 1];
      }
      return out;
    },
  };
}
