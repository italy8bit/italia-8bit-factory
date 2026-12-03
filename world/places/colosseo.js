// COLOSSEO al tramonto (anche versione notte: spec.time = "notte").
// Test di riconoscibilità: 1) pianta ellittica, 2) tre ordini di arcate + attico con finestrelle,
// 3) travertino color crema con il lato crollato che mostra la struttura interna.
import { skyDome, cloud, TEX, toon, hash } from '../lib/pixel.js';
import { mat, color, shadowy, umbrellaPine, terrain } from '../lib/kit.js';
import { applyCamera } from '../lib/cam.js';
import { walker, pigeon } from '../lib/people.js';

const A = 52, B = 43;                 // semiassi dell'ellisse esterna (metri, un po' ridotti)
const TIER = 10.5, ATTIC = 9.5, BAYS = 76;

function bayShape(THREE, w, h, archW, spring, attic = false) {
  const s = new THREE.Shape();
  const r = archW / 2;
  if (attic) {                                     // attico: pannello pieno con finestrella
    s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(w / 2, h); s.lineTo(-w / 2, h); s.lineTo(-w / 2, 0);
    const hole = new THREE.Path();
    hole.moveTo(-0.5, h * 0.55); hole.lineTo(0.5, h * 0.55); hole.lineTo(0.5, h * 0.75); hole.lineTo(-0.5, h * 0.75);
    s.holes.push(hole);
    return s;
  }
  s.moveTo(-w / 2, 0); s.lineTo(-r, 0); s.lineTo(-r, spring);
  s.absarc(0, spring, r, Math.PI, 0, true);
  s.lineTo(r, 0); s.lineTo(w / 2, 0); s.lineTo(w / 2, h); s.lineTo(-w / 2, h); s.lineTo(-w / 2, 0);
  return s;
}

export async function create(spec, { THREE, W, H }) {
  const night = spec.time === 'notte';
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.5, 1500);
  const sunDir = new THREE.Vector3(-0.9, 0.1, 0.35).normalize();
  const sky = skyDome(night ? 'notte' : 'cielo', { sunDir, hor: night ? 0.55 : 0.99, top: night ? 0.05 : 0.42 });
  sky.userData.noNormals = true; scene.add(sky);
  scene.add(new THREE.HemisphereLight(night ? 0x6a7fb4 : 0xffe0b8, night ? 0x14204a : 0x8a4450, night ? 0.45 : 1.0));
  const sun = new THREE.DirectionalLight(night ? 0x8090c0 : 0xffc080, night ? 0.4 : 2.4);
  sun.position.set(-170, 34, 70); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -90, right: 90, top: 90, bottom: -90, near: 1, far: 400 });
  scene.add(sun);
  if (night) {                                    // fari dal basso, caldi
    const up = new THREE.PointLight(0xffb060, 2.5, 140, 1.2); up.position.set(0, 2, 70); scene.add(up);
  }
  const trav = TEX.travertine(); trav.repeat.set(0.25, 0.25);
  const travMat = toon({ map: trav, color: new THREE.Color(night ? '#ccb6a0' : '#ffffff') });
  const innerMat = toon({ map: trav, color: new THREE.Color('#a8907e') });
  const darkMat = color('#4a2e3e');
  const group = new THREE.Group(); scene.add(group);

  // anelli: esterno (facciata) e interno (più basso e più scuro, visibile dagli archi)
  const rings = [{ a: A, b: B, tiers: 4, m: travMat, depth: 2.0 }, { a: A - 7, b: B - 7, tiers: 3, m: innerMat, depth: 1.6 }];
  const collapsed = th => {                       // lato crollato (a nord-est)
    const d = Math.atan2(Math.sin(th - 0.9), Math.cos(th - 0.9));
    return Math.abs(d) < 0.85 ? 1 : 0;
  };
  for (const [ri, R] of rings.entries()) {
    for (let i = 0; i < BAYS; i++) {
      const th0 = (i / BAYS) * Math.PI * 2, th1 = ((i + 1) / BAYS) * Math.PI * 2, th = (th0 + th1) / 2;
      const p0 = new THREE.Vector2(R.a * Math.cos(th0), R.b * Math.sin(th0));
      const p1 = new THREE.Vector2(R.a * Math.cos(th1), R.b * Math.sin(th1));
      const w = p0.distanceTo(p1);
      const cx = (p0.x + p1.x) / 2, cz = (p0.y + p1.y) / 2;
      const yaw = Math.atan2(p1.x - p0.x, p1.y - p0.y) - Math.PI / 2;
      const broken = ri === 0 && collapsed(th);
      for (let k = 0; k < R.tiers; k++) {
        if (broken && k >= 2) {                   // in alto mancano gli ordini: bordo a gradini
          if (k === 2 && hash(i, 3, 7) > 0.55) {
            const stub = new THREE.Mesh(new THREE.BoxGeometry(w, TIER * hash(i, 4, 2), R.depth), travMat);
            stub.position.set(cx, 2 * TIER + stub.geometry.parameters.height / 2, cz); stub.rotation.y = yaw; group.add(stub);
          }
          continue;
        }
        const attic = k === 3;
        const h = attic ? ATTIC : TIER;
        const geo = new THREE.ExtrudeGeometry(bayShape(THREE, w, h, w * 0.62, h * 0.55, attic), { depth: R.depth, bevelEnabled: false, curveSegments: 5 });
        geo.translate(0, 0, -R.depth / 2);
        const m = new THREE.Mesh(geo, R.m);
        m.position.set(cx, k * TIER, cz); m.rotation.y = yaw; group.add(m);
        // semicolonne e cornicione tra un ordine e l'altro
        if (ri === 0) {
          const col = new THREE.Mesh(new THREE.BoxGeometry(0.7, h, 0.5), travMat);
          col.position.set(p0.x + Math.cos(th0) * 0.0, k * TIER + h / 2, p0.y); col.rotation.y = yaw;
          col.translateZ(R.depth / 2 + 0.2); group.add(col);
          const corn = new THREE.Mesh(new THREE.BoxGeometry(w + 0.1, 0.6, 0.6), travMat);
          corn.position.set(cx, k * TIER + h - 0.3, cz); corn.rotation.y = yaw; corn.translateZ(R.depth / 2 + 0.25); group.add(corn);
        }
      }
    }
  }
  // gradinate (cavea) dentro: tronchi di cono ellittici scuri
  for (let k = 0; k < 4; k++) {
    const cav = new THREE.Mesh(new THREE.CylinderGeometry(A - 9 - k * 6, A - 14 - k * 6, 6, 48, 1, true), innerMat);
    cav.scale.set(1, 1, B / A); cav.position.y = 22 - k * 5.5; group.add(cav);
  }
  const arena = new THREE.Mesh(new THREE.CylinderGeometry(A - 32, A - 32, 0.5, 40), darkMat);
  arena.scale.set(1, 1, B / A); arena.position.y = 0.3; group.add(arena);
  shadowy(group);

  // piazza in sanpietrini, strada, pini marittimi, lampioni
  const cob = TEX.cobbles(); cob.repeat.set(300, 300);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), toon({ map: cob }));
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
  for (const [x, z, h] of [[-75, 60, 9], [70, 72, 8], [-95, 20, 10], [95, 30, 9], [-60, 95, 8], [40, 110, 9]]) {
    const p = umbrellaPine(h, 4.5); p.position.set(x, 0, z); scene.add(p);
  }
  const lamps = [];
  for (let i = 0; i < 6; i++) {
    const x = -50 + i * 20, z = 78;
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.16, 6, 6), color('#3a0c18')); pole.position.set(x, 3, z); scene.add(pole);
    const lamp = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.8, 0.6), new THREE.MeshBasicMaterial({ color: new THREE.Color(night ? '#fde680' : '#f4c63c') }));
    lamp.position.set(x, 6.3, z); scene.add(lamp); lamps.push(lamp);
  }
  // primo piano: pino che incornicia, lampione, dissuasori di travertino con fioriere
  const fgPine = umbrellaPine(15, 8); fgPine.position.set(-9, 0, 112); scene.add(fgPine);
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.14, 5.5, 6), color('#3a0c18')); pole.position.set(9, 2.75, 124); scene.add(pole);
  const lampF = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.7, 0.55), new THREE.MeshBasicMaterial({ color: new THREE.Color('#fde680') }));
  lampF.position.set(9, 5.7, 124); scene.add(lampF);
  for (let i = 0; i < 5; i++) {
    const b = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.32, 0.9, 8), travMat); b.position.set(-6 + i * 3.4, 0.45, 128); scene.add(b);
  }
  for (const x of [-9, 4]) {
    const pl = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.8, 1.0), travMat); pl.position.set(x, 0.4, 120); scene.add(pl);
    for (let k = 0; k < 9; k++) {
      const fl = new THREE.Mesh(new THREE.IcosahedronGeometry(0.22, 0), color(k % 3 ? '#46702a' : (k % 2 ? '#cc3424' : '#e49a92')));
      fl.position.set(x - 0.9 + (k % 5) * 0.45, 0.95 + (k % 2) * 0.15, 120 + (k % 3 - 1) * 0.25); scene.add(fl);
    }
  }
  shadowy(scene);
  // nuvole e passanti
  for (let k = 0; k < 7; k++) {
    const c = cloud(THREE, 80 + k * 10, 28, night ? 'notte' : 'cielo', k + 3, night ? 0.3 : 0.45 + 0.04 * k);
    c.position.set(-160 + k * 55, 120 + (k % 3) * 30, -300 + (k % 2) * 30); scene.add(c);
  }
  const people = [];
  for (let i = 0; i < 14; i++) {
    const w = walker(i + 1, 1);
    w.userData.path = [(-30 + hash(i, 1, 1) * 60), 70 + hash(i, 2, 1) * 50, hash(i, 3, 1) > 0.5 ? 1 : -1, hash(i, 4, 1)];
    scene.add(w); people.push(w);
  }
  const birds = [];
  for (let i = 0; i < 10; i++) { const p = pigeon(); p.scale.setScalar(1.3); scene.add(p); birds.push(p); }

  const keys = spec.camera || [
    { t: 0, eye: [6, 1.9, 140], target: [-2, 34, 0], mm: 24 },
    { t: 3, eye: [3, 2.1, 130], target: [-3, 35, 0], mm: 25 },
  ];
  return {
    scene, camera,
    post: { fogColor: night ? [0.08, 0.12, 0.3] : [1.0, 0.78, 0.55], fogNear: 60, fogFar: 500, fogSteps: 4,
            fogMax: night ? 0.5 : 0.55, sat: 1.2, ditherBias: 0.55, dither: 1.0 },
    update(t) {
      applyCamera(camera, keys, t, { hand: spec.hand, linear: spec.camLinear });
      for (const [i, w] of people.entries()) {
        const [x0, z, dir, ph] = w.userData.path;
        w.position.set(x0 + dir * t * 1.3, 0, z); w.rotation.y = dir > 0 ? Math.PI / 2 : -Math.PI / 2;
        w.userData.animate(ph + t * 1.6);
      }
      for (const [i, b] of birds.entries()) {
        const a = t * 0.5 + i * 0.6;
        b.position.set(-14 + i * 2.5 + Math.sin(a) * 3 + t * 5, 9 + i % 3 * 2 + Math.sin(a * 2) * 1.2, 112 - i * 1.5);
        b.rotation.y = Math.PI / 2; b.userData.flap(t * 5 + i * 0.3);
      }
    },
  };
}
