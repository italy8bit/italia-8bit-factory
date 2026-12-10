// COLLINA SUL MARE (video Santa Lucia, "il giorno piu' corto"): collinetta erbosa a destra con ulivi, pagliaio
// (l'asinello sbuca da dietro), mare fino all'orizzonte, promontorio lontano, sole grande che TRAMONTA nel mare.
// spec.fase = 'giorno' | 'tramonto' | 'notte' (il Python le fonde a dither: tre passate con la stessa camera).
// spec.sole = [{t, y}] quota del sole (sparisce sotto l'orizzonte); spec.lucia = [{t, x, a, z}].
import { skyDome, toon, hash, pixelTexture, smooth, cloudBand } from '../lib/pixel.js';
import { color, shadowy } from '../lib/kit.js';
import { orbitTrack, applyOrbit } from '../lib/orbitcam.js';

export const HILL = { x: 3.2, z: -2.0, h: 3.4, rx: 9, rz: 6 };
export const HAY = { x: -4.6, z: 3.0, h: 2.6, r: 1.4 };
const SUN = { x: -15, z: -300, r: 6 };

const FASI = {
  giorno:   { sky: 'azzurro', hor: 0.95, top: 0.45, hemi: [0xcfe8ff, 0x7a8a5a, 1.2], sun: [0xfff0d0, 1.8],
              sea: '#336ba3', grass: 0.62, fog: [0.75, 0.86, 0.95] },
  tramonto: { sky: 'cielo', hor: 0.78, top: 0.12, hemi: [0xffd8b8, 0x6a5a5a, 1.2], sun: [0xffb070, 1.5],
              sea: '#6a2448', grass: 0.5, fog: [0.95, 0.65, 0.55] },
  notte:    { sky: 'notte', hor: 0.62, top: 0.06, hemi: [0x9aaae8, 0x3a4476, 1.4], sun: [0xc8d4f4, 0.9],
              sea: '#202755', grass: 0.2, fog: [0.2, 0.22, 0.4] },
};

export async function create(spec, { THREE, W, H }) {
  const F = FASI[spec.fase || 'giorno'];
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, W / H, 0.5, 1500);
  const sky = skyDome(F.sky, { sunDir: new THREE.Vector3(0, -1, 0), hor: F.hor, top: F.top });
  sky.userData.noNormals = true; scene.add(sky);
  scene.add(new THREE.HemisphereLight(F.hemi[0], F.hemi[1], F.hemi[2]));
  const sunL = new THREE.DirectionalLight(F.sun[0], F.sun[1]);
  sunL.position.set(-50, 60, -30); sunL.castShadow = true;
  sunL.shadow.mapSize.set(2048, 2048);
  Object.assign(sunL.shadow.camera, { left: -40, right: 40, top: 30, bottom: -30, near: 1, far: 300 });
  scene.add(sunL);
  const basic = c => new THREE.MeshBasicMaterial({ color: new THREE.Color(c) });
  const box = (w, h, d, m, x, y, z, p = scene) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); p.add(o); return o; };

  // ---- prato (davanti) e spiaggetta, mare fino all'orizzonte, promontorio
  const grassT = pixelTexture(32, (x, y) => ['prato', F.grass + 0.12 * smooth(x, y, 5, 3) + (hash(x, y, 2) > 0.9 ? 0.12 : 0)]);
  grassT.repeat.set(50, 16);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(240, 70), toon({ map: grassT }));
  ground.rotation.x = -Math.PI / 2; ground.position.set(0, 0, 25); ground.receiveShadow = true; scene.add(ground);
  const sand = new THREE.Mesh(new THREE.PlaneGeometry(240, 4), color(spec.fase === 'notte' ? '#564a68' : '#f9d180'));
  sand.rotation.x = -Math.PI / 2; sand.position.set(0, 0.01, -12); scene.add(sand);
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(2800, 1400), basic(F.sea));
  sea.rotation.x = -Math.PI / 2; sea.position.set(0, -0.05, -712); sea.userData.noNormals = true; scene.add(sea);
  for (let i = 0; i < 3; i++) {                                                     // promontorio lontano
    const m = new THREE.Mesh(new THREE.ConeGeometry(40 + i * 12, 14 + i * 4, 6), color(spec.fase === 'notte' ? '#26324e' : '#6a7fb4'));
    m.position.set(120 + i * 40, 3, -330 - i * 20); m.scale.z = 0.4; scene.add(m);
  }

  // ---- collinetta (dove sta Lucia)
  const hill = new THREE.Mesh(new THREE.SphereGeometry(1, 14, 7, 0, Math.PI * 2, 0, Math.PI / 2), toon({ map: grassT }));
  hill.scale.set(HILL.rx, HILL.h, HILL.rz); hill.position.set(HILL.x, 0, HILL.z); scene.add(hill);
  const rock = (x, y, z, s) => { const r = new THREE.Mesh(new THREE.DodecahedronGeometry(s, 0), color('#aba1ac')); r.position.set(x, y, z); scene.add(r); };
  rock(-3.2, 0.3, 0.8, 0.5); rock(9.5, 0.4, 1.2, 0.6); rock(0.4, 1.9, 2.2, 0.4);

  // ---- ulivi (tronco storto + chioma a blocchi argentati)
  const olive = (x, z, s) => {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.scale.setScalar(s); scene.add(g);
    const t = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.32, 2.2, 6), color('#7d580e')); t.position.y = 1.1; t.rotation.z = 0.15; g.add(t);
    for (let k = 0; k < 5; k++) {
      const c = new THREE.Mesh(new THREE.DodecahedronGeometry(0.9 + hash(k, 1, 9) * 0.4, 0), color(k % 2 ? '#76c1ae' : '#4c923e'));
      c.position.set(Math.cos(k * 1.3) * 0.9, 2.4 + hash(k, 2, 9) * 0.6, Math.sin(k * 1.3) * 0.5); g.add(c);
    }
  };
  olive(-6.5, -3.0, 1.1); olive(-11, -1.0, 1.3); olive(12, -2.5, 1.2);
  // ---- 12/12: chicche: cipressi, fiori nel prato, staccionata, barca a vela all'orizzonte, nuvole (non di notte)
  const cypress = (x, z, h) => {
    const c = new THREE.Mesh(new THREE.ConeGeometry(h * 0.16, h, 7), color('#25552b')); c.position.set(x, h / 2 + 0.3, z); scene.add(c);
    const c2 = new THREE.Mesh(new THREE.ConeGeometry(h * 0.12, h * 0.55, 7), color('#367331')); c2.position.set(x - h * 0.03, h * 0.6, z + h * 0.05); scene.add(c2);
  };
  cypress(14.5, -4, 6); cypress(16, -5.5, 7.5); cypress(-14, -4.5, 6.5);
  const flowerM = ['#f4d13c', '#fff6ec', '#d23424', '#c86cc0'].map(c => color(c));
  for (let i = 0; i < 40; i++) {
    const x = -16 + hash(i, 1, 61) * 32, z = 1 + hash(i, 2, 61) * 7;
    if (Math.abs(x - HAY.x) < 2 && Math.abs(z - HAY.z) < 2) continue;
    box(0.18, 0.18, 0.18, flowerM[i % 4], x, 0.12, z);
  }
  for (let k = 0; k < 6; k++) {
    box(0.12, 0.9, 0.12, color('#7d580e'), 6 + k * 1.4, 0.45, 4.5);
    if (k < 5) for (const y of [0.35, 0.75]) box(1.45, 0.08, 0.06, color('#ae5835'), 6.7 + k * 1.4, y, 4.5);
  }
  const boat = new THREE.Group(); boat.position.set(40, 0, -160); scene.add(boat);
  box(5, 0.9, 1.4, color('#6e201c'), 0, 0.45, 0, boat);
  const sail = new THREE.Mesh(new THREE.ConeGeometry(1.8, 6, 3), color(spec.fase === 'notte' ? '#564a68' : '#fff6ec')); sail.position.set(0.3, 3.8, 0); sail.scale.z = 0.15; boat.add(sail);
  const clouds = spec.fase === 'notte' ? (() => {}) :
    cloudBand(THREE, scene, { seed: 61, ramp: spec.fase === 'tramonto' ? 'cielo' : 'bianco', tone: spec.fase === 'tramonto' ? 0.85 : 0.75, y: 22 });

  // ---- pagliaio (l'asinello sbuca da dietro)
  const hay = new THREE.Mesh(new THREE.ConeGeometry(HAY.r, HAY.h, 9), color('#f9d180'));
  hay.position.set(HAY.x, HAY.h / 2, HAY.z); scene.add(hay);
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.8, 4), color('#7d580e')); pole.position.set(HAY.x, HAY.h + 0.3, HAY.z); scene.add(pole);

  // ---- sole (disco + alone) e stelle (solo di notte)
  const sunG = new THREE.Group(); scene.add(sunG);
  const halo = new THREE.Mesh(new THREE.CircleGeometry(SUN.r * 1.35, 20), basic(spec.fase === 'tramonto' ? '#f05a34' : '#fde680'));
  const disc = new THREE.Mesh(new THREE.CircleGeometry(SUN.r, 20), basic(spec.fase === 'tramonto' ? '#fceb7d' : '#fff6ec'));
  disc.position.z = 0.5; sunG.add(halo); sunG.add(disc);
  sunG.traverse(o => { o.userData.noNormals = true; });
  sunG.visible = spec.fase !== 'notte';
  if (spec.fase === 'notte') {
    const sp = [];
    for (let i = 0; i < 300; i++) {
      const a = (hash(i, 1, 78) - 0.5) * 2.4, e = 0.03 + hash(i, 2, 78) * 0.9;
      sp.push(Math.sin(a) * 900 * Math.cos(e), 900 * Math.sin(e), -Math.cos(a) * 900 * Math.cos(e));
    }
    const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(sp, 3));
    const st = new THREE.Points(sg, new THREE.PointsMaterial({ color: new THREE.Color('#fff6ec'), size: 1, sizeAttenuation: false }));
    st.userData.noNormals = true; scene.add(st);
  }

  // ---- ombra di Lucia
  const lShadow = new THREE.Mesh(new THREE.CircleGeometry(0.5, 16), basic(spec.fase === 'notte' ? '#26324e' : '#367331'));
  lShadow.rotation.x = -Math.PI / 2; lShadow.userData.noNormals = true; scene.add(lShadow);

  shadowy(scene);
  ground.castShadow = false; sea.castShadow = false; sunG.traverse(o => { o.castShadow = false; });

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
  let lx = 0, la = 0, lz = 0, sy = 40;
  return {
    scene, camera,
    post: Object.assign({ fogColor: F.fog, fogNear: 120, fogFar: 600, fogSteps: 4, fogMax: 0.3,
                          sat: 1.2, ditherBias: 0.55, dither: 1.0 }, spec.post || {}),
    update(t) {
      clouds(t); boat.position.x = 40 - 1.2 * t;
      lx = keys(spec.lucia, t, 'x'); la = keys(spec.lucia, t, 'a'); lz = keys(spec.lucia, t, 'z');
      sy = keys(spec.sole, t, 'y') || 40;
      sunG.position.set(SUN.x, sy, SUN.z);
      applyOrbit(camera, track(t));
      sunG.lookAt(camera.position);
      lShadow.position.set(lx, la + 0.03, lz); lShadow.scale.set(1.4, 0.7, 1);
    },
    anchors() {
      const out = {};
      const pts = Object.assign({ piedi: [lx, la, lz], sole: [SUN.x, sy, SUN.z], sole_top: [SUN.x, sy + SUN.r, SUN.z], orizzonte: [SUN.x, 0, SUN.z],
                                  cima: [HILL.x, HILL.h, HILL.z], pagliaio_dx: [HAY.x + HAY.r * 0.9, 0, HAY.z],
                                  pagliaio_top: [HAY.x, HAY.h, HAY.z] }, spec.punti || {});
      for (const [k, p] of Object.entries(pts)) {
        vtmp.set(...p).project(camera);
        out[k] = [(vtmp.x + 1) / 2 * W, (1 - vtmp.y) / 2 * H, 1];
      }
      return out;
    },
  };
}
