// SIRACUSA di giorno, anno 304 (video Santa Lucia): piazzetta con case di pietra chiara a tetto piatto,
// una casetta bassa al centro (Lucia salta fuori da dietro e si siede sul tetto), dietro le rovine di un tempio
// dorico, palme e agavi, un muretto (l'asinello sbircia da dietro). Cielo azzurro, sole forte.
// spec.foro = true: niente case, il tempio INTERO piu' vicino (piazza del processo, pezzo 3); spec.wall sposta il muretto.
// I personaggi sono sprite disegnati dal Python: spec.lucia = [{t, x, a, z}], spec.punti = {nome: [x, y, z]}.
import { skyDome, cloud, TEX, toon, hash, pixelTexture } from '../lib/pixel.js';
import { mat, color, shadowy } from '../lib/kit.js';
import { orbitTrack, applyOrbit } from '../lib/orbitcam.js';

const FACADE = -3.0;
export const LOW = { x: 0.5, w: 5.2, h: 3.4, d: 5.0 };          // casetta bassa (tetto piatto, z da -3 a -8)
export const WALL = { x: 5.3, h: 1.25, z: -1.2, w: 2.6 };       // muretto dell'asinello

export async function create(spec, { THREE, W, H }) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, W / H, 0.5, 1500);
  const sunDir = new THREE.Vector3(-0.5, 0.6, 0.6).normalize();
  const sky = skyDome('azzurro', { sunDir, hor: 0.95, top: 0.5 });
  sky.userData.noNormals = true; scene.add(sky);
  scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x9a7a5a, 1.15));
  const sun = new THREE.DirectionalLight(0xfff0d0, 1.9);
  sun.position.set(-50, 70, 60); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -45, right: 45, top: 35, bottom: -35, near: 1, far: 300 });
  scene.add(sun);

  const box = (w, h, d, m, x, y, z, parent = scene) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); parent.add(o); return o; };
  const stone = ['#f4e1cd', '#f9d180', '#ecac7e', '#f1d3b5', '#eaa65a', '#feebb9'];
  const dark = color('#2a1c20');

  // ---- piazza lastricata
  const cob = pixelTexture(32, (x, y) => {                                         // lastricato chiaro a lastre
    const row = Math.floor(y / 8), off = (row % 2) * 8, gap = (y % 8 === 0) || ((x + off) % 16 === 0);
    return gap ? ['crema', 0.25] : ['crema', 0.6 + 0.12 * hash(Math.floor((x + off) / 16), row, 5) + (hash(x, y, 6) > 0.92 ? -0.1 : 0)];
  });
  cob.repeat.set(60, 20);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(240, 80), toon({ map: cob }));
  ground.rotation.x = -Math.PI / 2; ground.position.set(0, 0, 10); ground.receiveShadow = true; scene.add(ground);
  const field = new THREE.Mesh(new THREE.PlaneGeometry(400, 300), color('#a0a83c'));
  field.rotation.x = -Math.PI / 2; field.position.set(0, -0.02, -170); scene.add(field);

  // ---- case di pietra a due piani, tetto piatto con parapetto, balconi di ferro, persiane
  const house = (x, w, h, i) => {
    const g = new THREE.Group(); g.position.set(x, 0, FACADE - 4); scene.add(g);
    box(w, h, 8, color(stone[i % stone.length]), 0, h / 2, 0, g);
    box(w + 0.3, 0.4, 8.3, color('#d0af90'), 0, h + 0.2, 0, g);                    // cornicione
    box(w, 0.6, 0.3, color(stone[(i + 2) % stone.length]), 0, h + 0.7, 3.85, g);    // parapetto
    const cols = Math.max(2, Math.round(w / 2.6));
    for (let k = 0; k < cols; k++) {
      const wx = -w / 2 + (k + 0.5) * w / cols;
      if (k === Math.floor(cols / 2) && i % 2 === 0) {                              // portone
        box(1.3, 2.4, 0.15, color('#6e201c'), wx, 1.2, 4.02, g);
        box(1.6, 0.25, 0.3, color('#d0af90'), wx, 2.5, 4.08, g);
      } else {
        box(0.9, 1.4, 0.12, dark, wx, 1.6, 4.02, g);
        for (const s of [-1, 1]) box(0.45, 1.45, 0.12, color(i % 3 ? '#26797d' : '#336ba3'), wx + s * 0.68, 1.6, 4.05, g);
      }
      box(0.9, 1.5, 0.12, dark, wx, 4.4, 4.02, g);                                  // finestra del primo piano
      for (const s of [-1, 1]) box(0.45, 1.55, 0.12, color(i % 3 ? '#26797d' : '#336ba3'), wx + s * 0.68, 4.4, 4.05, g);
      if (hash(i, k, 3) > 0.4) {                                                    // balconcino di ferro
        box(1.6, 0.12, 0.7, color('#d0af90'), wx, 3.55, 4.35, g);
        box(1.6, 0.6, 0.06, color('#2a1c20'), wx, 3.9, 4.68, g);
        if (hash(i, k, 5) > 0.5) box(0.4, 0.4, 0.4, color('#d23424'), wx + 0.5, 3.85, 4.35, g);   // vaso di gerani
      }
    }
    return g;
  };
  const lowL = LOW.x - LOW.w / 2, lowR = LOW.x + LOW.w / 2;
  const foro = !!spec.foro;
  let xl = lowL, xr = lowR;
  if (!foro) for (let i = 0; i < 7; i++) { const w = 6 + hash(i, 1, 4) * 3; house(xl - w / 2, w, 6.2 + hash(i, 2, 4) * 1.6, i); xl -= w; }
  if (!foro) for (let i = 7; i < 14; i++) { const w = 6 + hash(i, 1, 4) * 3; house(xr + w / 2, w, 6.2 + hash(i, 2, 4) * 1.6, i); xr += w; }

  // ---- casetta bassa al centro (tetto piatto senza parapetto: Lucia si siede sul bordo)
  const L = LOW;
  if (!foro) {
  box(L.w, L.h, L.d, color('#feebb9'), L.x, L.h / 2, FACADE - L.d / 2);
  box(L.w + 0.3, 0.22, L.d + 0.3, color('#d0af90'), L.x, L.h + 0.11, FACADE - L.d / 2);
  box(1.2, 2.2, 0.15, color('#7d580e'), L.x - 1.2, 1.1, FACADE + 0.02);
  box(0.9, 1.0, 0.12, dark, L.x + 1.3, 1.9, FACADE + 0.02);
  for (const s of [-1, 1]) box(0.45, 1.05, 0.12, color('#26797d'), L.x + 1.3 + s * 0.68, 1.9, FACADE + 0.05);
  box(0.5, 0.5, 0.5, color('#d23424'), L.x + 2.0, L.h + 0.47, FACADE - 0.6);                  // vaso sul tetto
  }

  // ---- rovine del tempio dorico (dietro la casetta, si vedono sopra il tetto)
  const tz = foro ? -13 : -24, trav = color('#f1d3b5');
  box(26, 1.2, 9, trav, 1, 0.6, tz);
  box(24, 0.6, 7.6, trav, 1, 1.5, tz);
  const hs = foro ? [7.5, 7.5, 7.5, 7.5, 7.5, 7.5, 7.5] : [7.5, 7.5, 5.2, 7.5, 3.0, 7.5, 6.0];
  for (let i = 0; i < 7; i++) {
    const x = -9.5 + i * 3.5, h = hs[i];
    const c = new THREE.Mesh(new THREE.CylinderGeometry(1.05, 1.25, h, 12), trav); c.position.set(x, 1.8 + h / 2, tz + 2.5); scene.add(c);
    if (h > 7) box(2.3, 0.5, 2.3, trav, x, 1.8 + h + 0.25, tz + 2.5);
  }
  if (foro) {                                                                                 // tempio intero: architrave, fregio, frontone
    const top = 1.8 + 7.5 + 0.5;
    box(23.5, 1.1, 2.6, trav, 1, top + 0.55, tz + 2.5);
    box(23.5, 0.9, 2.4, color('#ecac7e'), 1, top + 1.55, tz + 2.5);
    for (let i = 0; i < 12; i++) box(0.9, 0.7, 0.1, color('#d0af90'), -9.6 + i * 1.92, top + 1.55, tz + 3.72);   // triglifi
    box(24.5, 0.35, 3.0, color('#d0af90'), 1, top + 2.15, tz + 2.5);
    const pg = new THREE.BufferGeometry();
    const yb = top + 2.33, yt = yb + 3.2, zf = tz + 3.9, zb = tz - 3.5;
    pg.setAttribute('position', new THREE.Float32BufferAttribute([
      -11.25, yb, zf, 13.25, yb, zf, 1, yt, zf,   -11.25, yb, zb, 1, yt, zb, 13.25, yb, zb,
      -11.25, yb, zf, 1, yt, zf, 1, yt, zb,   -11.25, yb, zf, 1, yt, zb, -11.25, yb, zb,
      13.25, yb, zf, 13.25, yb, zb, 1, yt, zb,   13.25, yb, zf, 1, yt, zb, 1, yt, zf], 3));
    pg.computeVertexNormals();
    scene.add(new THREE.Mesh(pg, trav));
    box(9, 6, 8, color('#7d580e'), 1, 5.6, tz - 1.5);                                         // cella in ombra dietro le colonne
    for (let i = 0; i < 3; i++) { const h = 0.9 - i * 0.3; box(26 + (i + 1) * 1.5, h, 1.0, trav, 1, h / 2, tz + 5.0 + i * 1.0); }   // gradini
  } else box(10.5, 1.1, 2.4, trav, -6, 1.8 + 7.5 + 1.05, tz + 2.5);                           // pezzo di architrave
  if (!foro) for (let i = 0; i < 5; i++) box(1.4, 0.7, 1.4, trav, -11 + i * 6 + hash(i, 1, 7) * 2, 0.35, tz + 6.5 + hash(i, 2, 7) * 2);  // rocchi a terra

  // ---- palme e agavi
  const palm = (x, z, h) => {
    const g = new THREE.Group(); g.position.set(x, 0, z); scene.add(g);
    for (let k = 0; k < 6; k++) { const s = box(0.5 - k * 0.03, h / 6, 0.5 - k * 0.03, color(k % 2 ? '#7d580e' : '#ca8c43'), Math.sin(k * 0.5) * 0.3, h / 12 + k * h / 6, 0, g); }
    for (let k = 0; k < 7; k++) {
      const leaf = box(3.2, 0.12, 0.7, color(k % 2 ? '#4c923e' : '#367331'), 0, h, 0, g);
      leaf.geometry.translate(1.6, 0, 0); leaf.rotation.y = k * 0.9; leaf.rotation.z = -0.45;
    }
  };
  if (!foro) palm(-6.5, -1.6, 7.5); palm(10.5, -1.8, 8.5); palm(-15, -1.5, 7);
  for (const [x, z] of (foro ? [[-11, -2.1]] : [[-4.2, -2.3], [3.6, -2.2], [-11, -2.1]])) {
    const ag = new THREE.Group(); ag.position.set(x, 0, z); scene.add(ag);
    for (let k = 0; k < 6; k++) { const l = box(0.18, 1.2, 0.4, color('#76c1ae'), 0, 0.5, 0, ag); l.rotation.z = (k - 2.5) * 0.3; l.rotation.y = k; }
  }

  // ---- muretto (l'asinello sbircia da dietro) e gradini
  const Wl = Object.assign({}, WALL, spec.wall || {});
  box(Wl.w, Wl.h, 0.5, color('#d0af90'), Wl.x, Wl.h / 2, Wl.z);
  box(Wl.w + 0.2, 0.15, 0.6, color('#f1d3b5'), Wl.x, Wl.h + 0.07, Wl.z);

  // ---- ombre dei personaggi
  const shMat = new THREE.MeshBasicMaterial({ color: new THREE.Color('#ca8c43') });
  const mkShadow = () => { const s = new THREE.Mesh(new THREE.CircleGeometry(0.5, 16), shMat); s.rotation.x = -Math.PI / 2; s.userData.noNormals = true; scene.add(s); return s; };
  const lShadow = mkShadow();

  shadowy(scene);
  ground.castShadow = false; field.castShadow = false;
  for (let k = 0; k < 5; k++) {
    const c = cloud(THREE, 60 + k * 10, 14, 'bianco', k + 21, 0.75);
    c.position.set(-180 + k * 90, 60 + (k % 2) * 16, -280); scene.add(c);
  }

  const track = orbitTrack(spec.camera || [{ t: 0, target: [0, 4.6, 0], dist: 75, pitch: 3, yaw: 0, mm: 120 }]);
  const lk = spec.lucia || [{ t: 0, x: 0, a: 0, z: 0 }];
  const interp = (t, key) => {
    if (t <= lk[0].t) return lk[0][key] ?? 0;
    for (let i = 0; i < lk.length - 1; i++) if (t <= lk[i + 1].t) {
      const u = (t - lk[i].t) / (lk[i + 1].t - lk[i].t); return (lk[i][key] ?? 0) + ((lk[i + 1][key] ?? 0) - (lk[i][key] ?? 0)) * u;
    }
    return lk[lk.length - 1][key] ?? 0;
  };
  const punti = spec.punti || {};
  const vtmp = new THREE.Vector3();
  let lx = 0, la = 0, lz = 0;
  return {
    scene, camera,
    post: Object.assign({ fogColor: [0.75, 0.86, 0.95], fogNear: 90, fogFar: 500, fogSteps: 4, fogMax: 0.4,
                          sat: 1.2, ditherBias: 0.55, dither: 1.0 }, spec.post || {}),
    update(t) {
      lx = interp(t, 'x'); la = interp(t, 'a'); lz = interp(t, 'z');
      const onRoof = la > 0.5 && lz > FACADE - L.d && lz < FACADE + 0.1 && Math.abs(lx - L.x) < L.w / 2;
      const ground0 = onRoof ? L.h + 0.23 : 0.02;
      lShadow.position.set(lx, ground0, lz);
      const k = Math.max(0.2, 1 - Math.max(0, la - (onRoof ? L.h : 0)) / 5);
      lShadow.scale.set(1.4 * k, 0.7 * k, 1);
      lShadow.visible = lz > FACADE - 0.2 || onRoof;
      applyOrbit(camera, track(t));
    },
    anchors() {
      const out = {};
      const pts = Object.assign({ piedi: [lx, la, lz], terra: [lx, 0, lz],
                                  tetto_dietro: [lx, L.h + 0.22, FACADE - L.d], tetto: [lx, L.h + 0.22, FACADE],
                                  muretto: [Wl.x, Wl.h + 0.14, Wl.z],
                                  muretto_sx: [Wl.x - Wl.w / 2, Wl.h, Wl.z], muretto_dx: [Wl.x + Wl.w / 2, Wl.h, Wl.z] }, punti);
      for (const [k, p] of Object.entries(pts)) {
        vtmp.set(...p).project(camera);
        out[k] = [(vtmp.x + 1) / 2 * W, (1 - vtmp.y) / 2 * H, 1];
      }
      return out;
    },
  };
}
