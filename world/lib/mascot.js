// MASCOTTE 8BIT ITALY: il lupo della scheda (reference/lupo/*.png), low poly con texture pixel.
// Proporzioni: circa 3 teste di altezza, testa grande e spettinata a ciuffi, guance a ciuffo crema, orecchie a punta
// con interno crema, occhi ambra grandi, sopracciglia nere spesse a ciuffo, muso corto crema, naso nero lucido,
// pancia crema, coda folta con punta crema. Colori fissi: pelo #865236, luce #B38459, crema #F6D7A3, contorno #271D19.
// Outfit: 'base' (bandana rossa) o 'mafioso' (smoking, camicia, cravatta sottile, fedora con fascia rossa, occhiali).
// Guarda verso +z, piedi a y = 0, alto circa 1,5. API: face({...}), glasses(k), reach(i, punto, pole), hand(i, tipo).
import * as THREE from '../vendor/three/three.module.js';
import { pixelTexture, hash, smooth, toon } from './pixel.js';

export const MASCOT_COLORS = ['#865236', '#B38459', '#F6D7A3', '#271D19', '#E08A1C', '#c62a24', '#1c1512', '#5c3622', '#6e4028', '#9c6a44', '#3e2a20', '#d8b484'];

const cache = {};
const tex = (name, fn) => cache[name] || (cache[name] = pixelTexture(16, fn));
const furT = () => tex('fur', (x, y) => {
  // pelo: tono pieno #865236 con poche ciocche chiare e scure (niente rumore)
  const st = ((x + Math.floor(y / 3) * 5) % 8 === 0 && y % 4 < 2) ? -0.2 : (((x * 3 + y * 5) % 13 === 0) ? 0.2 : 0);
  return ['lupo', 0.4 + st];
});
const creamT = () => tex('cream', (x, y) => ['lupocrema', 0.667 + (((x + y * 3) % 11 === 0) ? -0.2 : 0)]);
const suitT = () => tex('suit', (x, y) => ['smoking', 0.32 + 0.05 * (smooth(x, y, 6, 2) - 0.5) + ((x + y) % 7 === 0 ? 0.04 : 0)]);

const M = {};
function mats() {
  if (M.fur) return M;
  M.fur = toon({ map: furT() });
  M.cream = toon({ map: creamT() });
  M.ink = toon({ color: new THREE.Color('#271D19') });
  M.nose = toon({ color: new THREE.Color('#1c1512') });
  M.white = toon({ color: new THREE.Color('#fff6ec') });
  M.amber = toon({ color: new THREE.Color('#E08A1C'), emissive: new THREE.Color('#5a2a00') });
  M.pupil = new THREE.MeshBasicMaterial({ color: new THREE.Color('#120a0e') });
  M.shine = new THREE.MeshBasicMaterial({ color: new THREE.Color('#ffffff') });
  M.mouth = toon({ color: new THREE.Color('#6e201c') });
  M.tongue = toon({ color: new THREE.Color('#e9707a') });
  M.red = toon({ color: new THREE.Color('#c62a24') });
  M.suit = toon({ map: suitT() });
  M.satin = toon({ color: new THREE.Color('#1c1512'), emissive: new THREE.Color('#2e2420') });
  M.shirt = toon({ color: new THREE.Color('#fbf2dc') });
  M.black = toon({ color: new THREE.Color('#141010') });
  M.lens = toon({ color: new THREE.Color('#141418') });
  M.band = toon({ color: new THREE.Color('#c62a24') });
  return M;
}
const low = g => { const n = g.index ? g.toNonIndexed() : g; n.computeVertexNormals(); return n; };
function mesh(geo, m, x = 0, y = 0, z = 0, parent) {
  const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true;
  if (parent) parent.add(o); return o;
}
// ciuffo: cono a 4 facce dalla base (x,y,z) verso la direzione (dx,dy,dz)
function tuft(parent, m, x, y, z, dx, dy, dz, len, r) {
  const g = new THREE.ConeGeometry(r, len, 4); g.translate(0, len / 2, 0);
  const o = mesh(low(g), m, x, y, z, parent);
  o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(dx, dy, dz).normalize());
  return o;
}

export function createMascot(opts = {}) {
  const outfit = opts.outfit || 'base';
  const m = mats();
  const root = new THREE.Group();
  const hips = new THREE.Group(); hips.position.y = 0.46; root.add(hips);
  const maf = outfit === 'mafioso';

  // ---------------- gambe e piedi
  const legs = [];
  for (const sd of [-1, 1]) {
    const leg = new THREE.Group(); leg.position.set(sd * 0.12, 0, 0); hips.add(leg);
    mesh(low(new THREE.CylinderGeometry(0.1, 0.09, 0.4, 7)), maf ? m.suit : m.fur, 0, -0.22, 0, leg);
    if (maf) {
      const shoe = mesh(low(new THREE.IcosahedronGeometry(0.1, 1)), m.black, 0, -0.42, 0.06, leg); shoe.scale.set(1.0, 0.55, 1.5);
    } else {
      const foot = mesh(low(new THREE.IcosahedronGeometry(0.1, 1)), m.cream, 0, -0.42, 0.06, leg); foot.scale.set(1.1, 0.55, 1.4);
      for (const tx of [-0.04, 0, 0.04]) mesh(new THREE.BoxGeometry(0.008, 0.04, 0.03), m.ink, tx, -0.42, 0.2, leg);
    }
    legs.push(leg);
  }
  // ---------------- busto (pancia crema; smoking con revers lucidi, camicia, cravatta)
  const torso = new THREE.Group(); hips.add(torso);
  const body = mesh(low(new THREE.IcosahedronGeometry(0.25, 1)), maf ? m.suit : m.fur, 0, 0.25, 0, torso); body.scale.set(0.92, 1.12, 0.8);
  let tiePivot = null;
  if (maf) {
    const shirt = mesh(low(new THREE.CylinderGeometry(0.0, 0.13, 0.3, 3)), m.shirt, 0, 0.37, 0.205, torso);
    shirt.rotation.x = Math.PI; shirt.rotation.y = Math.PI; shirt.scale.z = 0.25;
    for (const sd of [-1, 1]) {                                           // revers di raso
      const lap = mesh(low(new THREE.CylinderGeometry(0.0, 0.05, 0.28, 3)), m.satin, sd * 0.115, 0.37, 0.21, torso);
      lap.rotation.set(Math.PI, 0, -sd * 0.32); lap.scale.z = 0.25;
    }
    for (const sd of [-1, 1]) { const col = mesh(new THREE.BoxGeometry(0.07, 0.045, 0.06), m.shirt, sd * 0.05, 0.5, 0.17, torso); col.rotation.z = sd * 0.5; }
    tiePivot = new THREE.Group(); tiePivot.position.set(0, 0.5, 0.215); torso.add(tiePivot);
    mesh(new THREE.BoxGeometry(0.04, 0.035, 0.025), m.black, 0, -0.01, 0, tiePivot);
    const tie = mesh(new THREE.BoxGeometry(0.032, 0.26, 0.015), m.black, 0, -0.15, 0, tiePivot);
    mesh(new THREE.BoxGeometry(0.008, 0.22, 0.004), m.satin, 0.008, -0.15, 0.009, tiePivot);
    for (const y of [0.17, 0.08]) mesh(new THREE.BoxGeometry(0.018, 0.018, 0.01), m.satin, 0.03, y, 0.225, torso);
    mesh(new THREE.BoxGeometry(0.06, 0.012, 0.01), m.shirt, 0.13, 0.36, 0.19, torso).rotation.y = 0.6;      // fazzoletto
  } else {
    const belly = mesh(low(new THREE.IcosahedronGeometry(0.15, 1)), m.cream, 0, 0.24, 0.1, torso); belly.scale.set(0.85, 1.55, 0.75);
    const band = new THREE.Group(); band.position.set(0, 0.5, 0); torso.add(band);
    mesh(low(new THREE.CylinderGeometry(0.15, 0.19, 0.07, 8)), m.red, 0, 0, 0, band);
    tiePivot = new THREE.Group(); tiePivot.position.set(0, -0.01, 0.17); band.add(tiePivot);
    const fl = mesh(low(new THREE.ConeGeometry(0.12, 0.16, 3)), m.red, 0, -0.07, 0, tiePivot); fl.rotation.z = Math.PI; fl.scale.z = 0.35;
    for (const sd of [-1, 1]) { const k = mesh(low(new THREE.ConeGeometry(0.04, 0.12, 3)), m.red, sd * 0.07, 0.0, 0.0, tiePivot); k.rotation.z = sd * 1.9; k.scale.z = 0.4; }
  }
  // ---------------- coda folta con punta crema
  const tail = new THREE.Group(); tail.position.set(0.05, 0.05, -0.18); hips.add(tail);
  const t1 = mesh(low(new THREE.IcosahedronGeometry(0.13, 1)), m.fur, 0.12, 0.08, -0.08, tail); t1.scale.set(1.0, 1.6, 0.8); t1.rotation.z = -0.9;
  const t2 = mesh(low(new THREE.IcosahedronGeometry(0.1, 1)), m.cream, 0.26, 0.26, -0.12, tail); t2.scale.set(0.9, 1.4, 0.8); t2.rotation.z = -0.6;
  tail.rotation.y = -0.5;

  // ---------------- testa
  const neck = new THREE.Group(); neck.position.y = 0.52; torso.add(neck);
  const head = new THREE.Group(); head.position.y = 0.22; neck.add(head);
  const headScale = new THREE.Group(); head.add(headScale);                // per lo squash and stretch
  const H = headScale;
  const skull = mesh(low(new THREE.IcosahedronGeometry(0.23, 1)), m.fur, 0, 0.01, -0.01, H); skull.scale.set(1.1, 0.98, 0.95);
  // ciuffi del pelo attorno alla sagoma (sopra e ai lati marroni, guance in basso crema)
  for (const [a, len, r, lean] of [[0.42, 0.1, 0.06, 0.3], [0.62, 0.13, 0.055, 0.5], [0.78, 0.15, 0.06, 0.2], [0.92, 0.12, 0.05, -0.3],
    [1.1, 0.13, 0.055, 0.4], [1.3, 0.1, 0.05, -0.2], [2.25, 0.1, 0.06, 0.2], [2.45, 0.12, 0.06, -0.1], [2.65, 0.1, 0.055, 0.2], [0.2, 0.09, 0.06, 0], [2.9, 0.09, 0.06, 0]]) {
    tuft(H, m.fur, Math.cos(a) * 0.2, 0.02 + Math.sin(a) * 0.19, -0.04, Math.cos(a) + lean * 0.3, Math.sin(a) * 1.1, 0.1, len, r);
  }
  for (const sd of [-1, 1]) {
    for (let i = 0; i < 4; i++) {                                           // guance spettinate
      const a = -0.05 - i * 0.28;
      tuft(H, i < 2 ? m.fur : m.cream, sd * (0.22 - i * 0.02), -0.02 + Math.sin(a) * 0.12, 0.02 + i * 0.02,
        sd * Math.cos(a), Math.sin(a) - 0.2, 0.15, 0.1 + 0.02 * (i % 2), 0.045);
    }
  }
  // maschera crema della parte bassa del viso + muso corto
  const mask = mesh(low(new THREE.IcosahedronGeometry(0.16, 1)), m.cream, 0, -0.085, 0.1, H); mask.scale.set(1.25, 0.72, 0.85);
  for (const sd of [-1, 1]) { const c = mesh(low(new THREE.IcosahedronGeometry(0.075, 1)), m.cream, sd * 0.11, -0.06, 0.14, H); c.scale.set(1, 0.8, 0.7); }
  const snout = mesh(low(new THREE.IcosahedronGeometry(0.075, 1)), m.cream, 0, -0.045, 0.21, H); snout.scale.set(1.05, 0.78, 0.95);
  const nose = mesh(low(new THREE.IcosahedronGeometry(0.042, 1)), m.nose, 0, -0.012, 0.285, H); nose.scale.set(1.3, 0.85, 0.85);
  mesh(new THREE.BoxGeometry(0.022, 0.01, 0.01), m.shine, -0.018, 0.012, 0.316, H);
  // bocca: sorriso storto (tubo sottile), bocca aperta per il ghigno (interno, lingua, denti, canini)
  const smilePts = (k, crook) => [[-0.1, -0.075 + 0.012 * k], [-0.055, -0.105 - 0.01 * k], [0.0, -0.1 - 0.012 * k], [0.05, -0.098 - 0.01 * k + crook * 0.015], [0.1, -0.06 + 0.014 * k + crook * 0.02]];
  let smile = null;
  const setSmileCurve = (k, crook) => {
    const pts = smilePts(k, crook).map(([x, y]) => new THREE.Vector3(x, y, 0.235 + 0.04 * Math.cos(x * 9)));
    const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 16, 0.007, 4, false);
    if (smile) { smile.geometry.dispose(); smile.geometry = g; } else smile = mesh(g, m.ink, 0, 0, 0, H);
  };
  setSmileCurve(0, 1);
  const mouthG = new THREE.Group(); mouthG.position.set(0, -0.1, 0.235); H.add(mouthG);
  const mouthIn = mesh(low(new THREE.IcosahedronGeometry(0.06, 1)), m.mouth, 0, -0.025, 0, mouthG); mouthIn.scale.set(1.4, 0.9, 0.35);
  const tongue = mesh(low(new THREE.IcosahedronGeometry(0.035, 1)), m.tongue, 0, -0.05, 0.012, mouthG); tongue.scale.set(1.3, 0.6, 0.5);
  const teeth = mesh(new THREE.BoxGeometry(0.11, 0.016, 0.02), m.white, 0, 0.005, 0.012, mouthG);
  const fangs = [];
  for (const sd of [-1, 1]) { const f = mesh(low(new THREE.ConeGeometry(0.012, 0.03, 3)), m.white, sd * 0.045, -0.012, 0.016, mouthG); f.rotation.z = Math.PI; fangs.push(f); }
  const toothSpark = new THREE.Object3D(); toothSpark.position.set(0.045, -0.012, 0.03); mouthG.add(toothSpark);
  mouthG.visible = false;
  // occhi ambra grandi con palpebre (ciglio chiuso = arco scuro) e sopracciglia nere spesse a ciuffo
  const eyes = [];
  for (const sd of [-1, 1]) {
    const e = new THREE.Group(); e.position.set(sd * 0.088, 0.035, 0.19); H.add(e);
    const ball = mesh(low(new THREE.IcosahedronGeometry(0.058, 1)), m.white, 0, 0, 0, e); ball.scale.set(0.85, 1.1, 0.5);
    const iris = new THREE.Group(); iris.position.z = 0.026; e.add(iris);
    const ir = mesh(new THREE.CylinderGeometry(0.034, 0.034, 0.008, 10), m.amber, 0, 0, 0, iris); ir.rotation.x = Math.PI / 2; ir.scale.set(0.9, 1, 1.15);
    const pu = mesh(new THREE.CylinderGeometry(0.019, 0.019, 0.01, 8), m.pupil, 0, -0.002, 0.004, iris); pu.rotation.x = Math.PI / 2; pu.scale.set(0.9, 1, 1.2);
    mesh(new THREE.BoxGeometry(0.014, 0.014, 0.006), m.shine, -0.012, 0.014, 0.01, iris);
    const lid = mesh(low(new THREE.IcosahedronGeometry(0.06, 1)), m.fur, 0, 0, 0.004, e); lid.scale.set(0.9, 1.15, 0.52);
    const lash = mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(-0.045, -0.005, 0.034), new THREE.Vector3(0, -0.025, 0.04), new THREE.Vector3(0.045, -0.005, 0.034)]), 8, 0.006, 4), m.ink, 0, 0, 0, e);
    const brow = new THREE.Group(); brow.position.set(0, 0.075, 0.025); e.add(brow);
    mesh(new THREE.BoxGeometry(0.1, 0.032, 0.03), m.ink, 0, 0, 0, brow);
    for (let k = 0; k < 3; k++) { const b = mesh(low(new THREE.ConeGeometry(0.012, 0.04, 3)), m.ink, (k - 1) * 0.03, 0.02, 0, brow); b.rotation.z = -sd * 0.6; }
    eyes.push({ e, iris, lid, lash, brow, sd });
  }
  // orecchie a punta con interno crema (escono ai lati del cappello)
  const ears = [];
  for (const sd of [-1, 1]) {
    const p = new THREE.Group(); p.position.set(sd * (maf ? 0.17 : 0.14), 0.17, -0.03); H.add(p);
    const ear = mesh(low(new THREE.ConeGeometry(0.085, 0.24, 4)), m.fur, 0, 0.11, 0, p); ear.rotation.y = Math.PI / 4; ear.scale.z = 0.6;
    const inn = mesh(low(new THREE.ConeGeometry(0.05, 0.17, 3)), m.cream, 0, 0.09, 0.03, p); inn.scale.z = 0.35;
    ears.push({ p, sd });
  }
  // ---------------- cappello e occhiali (mafioso)
  let hat = null, glassesG = null, glassesShine = [];
  if (maf) {
    hat = new THREE.Group(); hat.position.set(0, 0.2, -0.01); hat.rotation.x = 0.1; H.add(hat);
    const crown = mesh(low(new THREE.CylinderGeometry(0.15, 0.185, 0.17, 8)), m.black, 0, 0.09, 0, hat); crown.scale.z = 0.92;
    const dent = mesh(low(new THREE.ConeGeometry(0.12, 0.05, 4)), m.black, 0, 0.18, 0, hat); dent.rotation.y = Math.PI / 4; dent.scale.set(1, 0.6, 0.6);
    mesh(new THREE.BoxGeometry(0.04, 0.03, 0.2), new THREE.MeshBasicMaterial({ color: new THREE.Color('#2a2228') }), 0, 0.18, 0, hat);   // piega sulla cupola
    const band = mesh(low(new THREE.CylinderGeometry(0.188, 0.19, 0.045, 8)), m.band, 0, 0.03, 0, hat); band.scale.z = 0.93;
    const brim = mesh(low(new THREE.CylinderGeometry(0.28, 0.28, 0.022, 14)), m.black, 0, 0.0, 0.01, hat); brim.scale.z = 0.95;
    const rim = mesh(new THREE.TorusGeometry(0.28, 0.012, 4, 14), m.black, 0, 0.012, 0.01, hat); rim.rotation.x = Math.PI / 2; rim.scale.y = 0.95;
    glassesG = new THREE.Group(); glassesG.position.set(0, 0.035, 0.235); H.add(glassesG);
    for (const sd of [-1, 1]) {
      const lens = mesh(new THREE.BoxGeometry(0.125, 0.085, 0.016), m.lens, sd * 0.07, 0, 0, glassesG);
      const lr = mesh(low(new THREE.CylinderGeometry(0.062, 0.062, 0.016, 8)), m.lens, sd * 0.07, -0.022, 0, glassesG); lr.rotation.x = Math.PI / 2; lr.scale.set(1, 1, 0.7);
      const sh = mesh(new THREE.BoxGeometry(0.03, 0.01, 0.004), m.shine, sd * 0.065 - 0.022, 0.018, 0.01, glassesG); sh.rotation.z = 0.5; glassesShine.push(sh);
      const arm = mesh(new THREE.BoxGeometry(0.012, 0.012, 0.16), m.lens, sd * 0.115, 0.01, -0.08, glassesG);
    }
    mesh(new THREE.BoxGeometry(0.04, 0.012, 0.012), m.lens, 0, 0.018, 0, glassesG);
  }
  // ---------------- braccia (spalla, gomito, zampa con indice, medio e pollice)
  const arms = [];
  for (const sd of [-1, 1]) {
    const sh = new THREE.Group(); sh.position.set(sd * 0.24, 0.45, 0); torso.add(sh);
    mesh(low(new THREE.CylinderGeometry(0.075, 0.065, 0.24, 7)), maf ? m.suit : m.fur, 0, -0.12, 0, sh);
    const el = new THREE.Group(); el.position.y = -0.24; sh.add(el);
    mesh(low(new THREE.CylinderGeometry(0.065, 0.06, 0.22, 7)), maf ? m.suit : m.fur, 0, -0.11, 0, el);
    if (maf) mesh(low(new THREE.CylinderGeometry(0.058, 0.058, 0.03, 7)), m.shirt, 0, -0.215, 0, el);
    const paw = new THREE.Group(); paw.position.y = -0.24; el.add(paw);
    const palm = mesh(low(new THREE.IcosahedronGeometry(0.07, 1)), m.fur, 0, -0.03, 0, paw); palm.scale.set(1, 1, 0.8);
    const fingers = [];
    for (const [fx, len] of [[-0.022, 0.09], [0.022, 0.085]]) {
      const f = new THREE.Group(); f.position.set(fx * sd, -0.07, 0.025); paw.add(f);
      mesh(new THREE.BoxGeometry(0.032, len, 0.032), m.fur, 0, -len / 2, 0, f);
      mesh(new THREE.BoxGeometry(0.03, 0.02, 0.03), m.cream, 0, -len + 0.006, 0.004, f);
      fingers.push(f);
    }
    const thumb = mesh(new THREE.BoxGeometry(0.03, 0.07, 0.03), m.fur, -sd * 0.06, -0.02, 0.03, paw); thumb.rotation.z = sd * 0.5;
    arms.push({ sh, el, paw, fingers, thumb, sd, L1: 0.24, L2: 0.27 });
  }
  root.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });

  const W = { root, hips, torso, neck, head, headScale, eyes, ears, arms, legs, tail, tiePivot, hat, glassesG, mouthG, toothSpark, outfit };
  // ---------------- IK a 2 ossa (come world/lib/wolf.js)
  const vA = new THREE.Vector3(), q = new THREE.Quaternion(), DOWN = new THREE.Vector3(0, -1, 0);
  W.reach = (i, target, pole) => {
    const a = arms[i];
    root.updateMatrixWorld(true);
    const S = a.sh.getWorldPosition(vA).clone();
    const sc = root.scale.x, L1 = a.L1 * sc, L2 = a.L2 * sc;
    const d0 = target.clone().sub(S); let d = d0.length();
    const Lmax = L1 + L2 - 0.004; if (d > Lmax) { d0.multiplyScalar(Lmax / d); d = Lmax; }
    const dir = d0.clone().normalize();
    const A = Math.acos(Math.min(1, Math.max(-1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))));
    const p = pole.clone().sub(dir.clone().multiplyScalar(pole.dot(dir)));
    if (p.lengthSq() < 1e-6) p.set(0, -1, 0); p.normalize();
    const u = dir.clone().multiplyScalar(Math.cos(A)).add(p.multiplyScalar(Math.sin(A))).normalize();
    const E = S.clone().add(u.clone().multiplyScalar(L1));
    const f = S.clone().add(d0).sub(E).normalize();
    const qW = new THREE.Quaternion().setFromUnitVectors(DOWN, u);
    a.sh.parent.getWorldQuaternion(q);
    a.sh.quaternion.copy(q.clone().invert().multiply(qW));
    const axis = new THREE.Vector3().crossVectors(u, f);
    const ang = Math.atan2(axis.length(), u.dot(f));
    if (axis.lengthSq() > 1e-10) a.el.quaternion.setFromAxisAngle(axis.normalize().applyQuaternion(qW.clone().invert()), ang);
    else a.el.quaternion.identity();
  };
  W.hand = (i, kind = 'fist', twist = 0) => {          // 'fist' | 'point' (indice) | 'two' (indice e medio) | 'open'
    const a = arms[i];
    const curl = (f, c) => { f.rotation.x = c; };
    curl(a.fingers[0], kind === 'fist' ? 1.9 : 0);
    curl(a.fingers[1], kind === 'two' || kind === 'open' ? 0 : 1.9);
    a.paw.rotation.y = twist;
  };
  // espressione: smile 0..1 (sorriso storto), grin 0..1 (bocca aperta), brows [sx, dx] (-1 aggrottato .. 1 alzato),
  // lids [sx, dx] (0 aperto .. 1 chiuso), look [x, y], ears 0..1 (dritte)
  W.face = ({ grin = 0, crook = 1, brows = [0, 0], lids = [0, 0], look = [0, 0], ears: er = 0 } = {}) => {
    setSmileCurve(Math.min(1, grin * 1.2), crook * (1 - grin * 0.6));
    mouthG.visible = grin > 0.05;
    mouthG.scale.set(0.6 + 0.5 * grin, Math.max(0.05, grin), 1);
    for (const ey of eyes) {
      const i = ey.sd < 0 ? 1 : 0;                     // sd -1 = occhio destro del lupo (a sinistra nell'immagine)
      const cl = Math.min(1, Math.max(0, lids[i]));
      ey.lid.visible = cl > 0.05 && cl < 0.95;
      ey.lid.scale.set(0.9, 1.15 * cl, 0.52); ey.lid.position.y = 0.065 * (1 - cl);
      ey.lash.visible = cl >= 0.95;
      ey.iris.visible = cl < 0.95;
      ey.e.children[0].visible = cl < 0.95;
      ey.iris.position.x = look[0] * 0.012; ey.iris.position.y = look[1] * 0.01;
      const b = brows[i];
      ey.brow.position.y = 0.075 + 0.028 * b - (cl > 0.95 ? 0.01 : 0);
      ey.brow.rotation.z = ey.sd * (0.38 - 0.3 * b);    // fiero: punte interne in giù
    }
    for (const ea of ears) { ea.p.rotation.z = -ea.sd * (0.32 - 0.22 * er); ea.p.rotation.x = -0.1 + 0.15 * er; }
  };
  W.glasses = (k) => {                                  // 0 = sugli occhi, 1 = abbassati sul naso
    if (!glassesG) return;
    glassesG.position.set(0, 0.035 - 0.062 * k, 0.235 + 0.06 * k);     // scivolano sulla punta del muso
    glassesG.rotation.x = 0.45 * k;
  };
  W.hand(0, 'fist'); W.hand(1, 'fist'); W.face({}); W.glasses(0);
  return W;
}
