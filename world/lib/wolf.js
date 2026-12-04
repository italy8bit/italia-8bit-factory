// Il lupo mascotte 8BIT ITALY: modello low poly con texture a pixel, bandana rossa, nessun outfit.
// Guarda verso +z, piedi a y = 0, alto circa 1,55 m. Braccia a 2 ossa con IK (la zampa raggiunge un punto),
// testa con orecchie, sopracciglia, palpebre e mascella per il lip sync (A, E, O, U/W, M/B/P, chiusa).
import * as THREE from '../vendor/three/three.module.js';
import { pixelTexture, hash, smooth, toon } from './pixel.js';

let _fur = null, _furLight = null;
function furTex() {
  if (!_fur) _fur = pixelTexture(16, (x, y) => {
    const stroke = ((x + Math.floor(y / 3)) % 5 === 0) ? -0.14 : 0;
    return ['pelo', 0.5 + 0.1 * (smooth(x, y, 5, 3) - 0.5) + stroke + (hash(x, y, 7) > 0.9 ? 0.1 : 0)];
  });
  return _fur;
}
function furLightTex() {
  if (!_furLight) _furLight = pixelTexture(16, (x, y) => {
    const stroke = ((x + Math.floor(y / 3)) % 5 === 0) ? -0.1 : 0;
    return ['lino', 0.62 + 0.1 * (smooth(x, y, 5, 4) - 0.5) + stroke];
  });
  return _furLight;
}
const mFur = () => toon({ map: furTex() });
const mFurL = () => toon({ map: furLightTex() });
const mCol = (hex, o = {}) => toon({ color: new THREE.Color(hex), ...o });

function mesh(geo, mat, x = 0, y = 0, z = 0) {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z);
  m.castShadow = true; m.receiveShadow = true; return m;
}
const low = g => { const n = g.toNonIndexed(); n.computeVertexNormals(); return n; };

// Viseme: [apertura mascella 0..1, larghezza bocca, arrotondamento]
export const VISEMES = {
  rest: [0.0, 1.0, 0.0], M: [0.0, 0.85, 0.0], A: [1.0, 1.1, 0.0], E: [0.5, 1.25, 0.0],
  O: [0.75, 0.75, 1.0], U: [0.35, 0.6, 1.0], C: [0.22, 1.0, 0.0], F: [0.12, 1.1, 0.0],
};
export function charViseme(ch) {
  const c = ch.toLowerCase();
  if ('aà'.includes(c)) return 'A';
  if ('eièéy'.includes(c)) return 'E';
  if ('oò'.includes(c)) return 'O';
  if ('uùwq'.includes(c)) return 'U';
  if ('mbp'.includes(c)) return 'M';
  if ('fv'.includes(c)) return 'F';
  if (/[a-z]/.test(c)) return 'C';
  return 'rest';
}
// Bocca nel tempo da una lista di battute {t0, t1, text}: ogni carattere occupa lo stesso tempo.
export function mouthAt(lines, t) {
  for (const ln of lines) {
    if (t < ln.t0 - 0.05 || t > ln.t1 + 0.05) continue;
    const s = ln.text, n = s.length, u = (t - ln.t0) / (ln.t1 - ln.t0) * n;
    const i = Math.floor(u), f = u - i;
    const va = VISEMES[charViseme(s[Math.max(0, Math.min(n - 1, i))] || ' ')];
    const vb = VISEMES[charViseme(s[Math.max(0, Math.min(n - 1, i + 1))] || ' ')];
    const k = Math.min(1, Math.max(0, (f - 0.55) / 0.45));          // passaggio rapido nell'ultima parte
    const out = va.map((v, j) => v + (vb[j] - v) * k);
    if (t < ln.t0 || t > ln.t1) out[0] *= 0.3;
    return out;
  }
  return VISEMES.rest;
}

export function createWolf() {
  const root = new THREE.Group();
  const hips = new THREE.Group(); hips.position.y = 0.62; root.add(hips);
  const fur = mFur(), furL = mFurL(), ink = mCol('#2a1018'), red = mCol('#cc3424');
  const white = mCol('#fff6ec'), pink = mCol('#e49a92'), mouthIn = mCol('#5c1f2e');

  // gambe (un segmento + piede), perno all'anca
  const legs = [];
  for (const sd of [-1, 1]) {
    const leg = new THREE.Group(); leg.position.set(sd * 0.12, 0, 0); hips.add(leg);
    const thigh = mesh(low(new THREE.CylinderGeometry(0.085, 0.07, 0.56, 6)), fur, 0, -0.28, 0); leg.add(thigh);
    const foot = new THREE.Group(); foot.position.set(0, -0.56, 0.0); leg.add(foot);
    foot.add(mesh(low(new THREE.BoxGeometry(0.15, 0.08, 0.24)), furL, 0, -0.02, 0.06));
    for (const tx of [-0.045, 0, 0.045]) foot.add(mesh(new THREE.BoxGeometry(0.035, 0.03, 0.03), ink, tx, -0.035, 0.185));
    legs.push({ leg, foot });
  }
  // busto
  const torso = new THREE.Group(); hips.add(torso);
  torso.add(mesh(low(new THREE.CylinderGeometry(0.2, 0.25, 0.56, 7)), fur, 0, 0.27, 0));
  const belly = mesh(low(new THREE.CylinderGeometry(0.13, 0.17, 0.44, 6, 1, false, -0.9, 1.8)), furL, 0, 0.24, 0.065);
  torso.add(belly);
  // bandana: anello + triangolo davanti + nodo dietro (il triangolo segue in ritardo)
  const band = new THREE.Group(); band.position.y = 0.55; torso.add(band);
  band.add(mesh(low(new THREE.CylinderGeometry(0.17, 0.2, 0.08, 8)), red, 0, 0, 0));
  const flapPivot = new THREE.Group(); flapPivot.position.set(0, 0.0, 0.17); band.add(flapPivot);
  const flapGeo = new THREE.ConeGeometry(0.15, 0.2, 3); flapGeo.rotateY(Math.PI / 6 * 3); flapGeo.rotateZ(Math.PI);
  const flap = mesh(low(flapGeo), red, 0, -0.08, 0.02); flap.scale.set(1.1, 1, 0.35); flapPivot.add(flap);
  // puntini bianchi sulla bandana
  for (const [x, y] of [[-0.05, -0.04], [0.05, -0.04], [0, -0.11]]) flapPivot.add(mesh(new THREE.BoxGeometry(0.022, 0.022, 0.01), white, x, y, 0.06));
  band.add(mesh(new THREE.BoxGeometry(0.07, 0.06, 0.06), red, 0, 0.0, -0.19));

  // testa
  const neck = new THREE.Group(); neck.position.y = 0.58; torso.add(neck);
  const head = new THREE.Group(); head.position.y = 0.2; head.scale.setScalar(1.18); neck.add(head);
  const skull = mesh(low(new THREE.IcosahedronGeometry(0.22, 1)), fur, 0, 0.02, -0.02); skull.scale.set(1.0, 0.92, 0.95); head.add(skull);
  // guance a ciuffo
  for (const sd of [-1, 1]) {
    const ch = mesh(low(new THREE.ConeGeometry(0.07, 0.14, 4)), furL, sd * 0.19, -0.08, 0.04);
    ch.rotation.z = sd * 2.2; head.add(ch);
  }
  // muso (parte superiore) + naso
  const snout = mesh(low(new THREE.CylinderGeometry(0.075, 0.11, 0.2, 6)), furL, 0, -0.05, 0.2);
  snout.rotation.x = Math.PI / 2; snout.scale.set(1.15, 1, 0.75); head.add(snout);
  const nose = mesh(low(new THREE.IcosahedronGeometry(0.034, 0)), ink, 0, -0.015, 0.3); nose.scale.set(1.25, 0.8, 0.8); head.add(nose);
  // bocca: interno scuro + denti + mascella che si apre
  const mouth = new THREE.Group(); mouth.position.set(0, -0.12, 0.2); head.add(mouth);
  const inner = mesh(new THREE.BoxGeometry(0.14, 0.09, 0.1), mouthIn, 0, -0.03, 0.02); mouth.add(inner);
  const tongue = mesh(new THREE.BoxGeometry(0.09, 0.03, 0.08), pink, 0, -0.06, 0.02); mouth.add(tongue);
  const teeth = mesh(new THREE.BoxGeometry(0.12, 0.022, 0.02), white, 0, -0.005, 0.085); mouth.add(teeth);
  const jaw = new THREE.Group(); jaw.position.set(0, -0.01, -0.06); mouth.add(jaw);
  const jawM = mesh(low(new THREE.BoxGeometry(0.15, 0.045, 0.18)), furL, 0, -0.025, 0.085); jaw.add(jawM);
  // occhi: bianco, pupilla, palpebra (si abbassa), sopracciglio
  const eyes = [];
  for (const sd of [-1, 1]) {
    const e = new THREE.Group(); e.position.set(sd * 0.085, 0.05, 0.17); head.add(e);
    const ball = mesh(low(new THREE.IcosahedronGeometry(0.055, 1)), white, 0, 0, 0); ball.scale.set(1, 1.2, 0.55); e.add(ball);
    const pup = mesh(new THREE.BoxGeometry(0.034, 0.048, 0.02), ink, 0, -0.004, 0.028); e.add(pup);
    const glint = mesh(new THREE.BoxGeometry(0.012, 0.012, 0.01), white, -0.008, 0.012, 0.04); e.add(glint);
    const lid = mesh(new THREE.BoxGeometry(0.105, 0.12, 0.03), fur, 0, 0.0, 0.03); lid.geometry.translate(0, 0.06, 0); e.add(lid);
    const brow = mesh(new THREE.BoxGeometry(0.1, 0.03, 0.04), ink, 0, 0.085, 0.03); e.add(brow);
    eyes.push({ e, pup, glint, lid, brow, sd });
  }
  // orecchie
  const ears = [];
  for (const sd of [-1, 1]) {
    const p = new THREE.Group(); p.position.set(sd * 0.12, 0.16, -0.04); head.add(p);
    const ear = mesh(low(new THREE.ConeGeometry(0.075, 0.2, 4)), fur, 0, 0.09, 0); ear.rotation.y = Math.PI / 4; p.add(ear);
    const inn = mesh(low(new THREE.ConeGeometry(0.04, 0.13, 3)), pink, 0, 0.07, 0.035); inn.scale.z = 0.4; p.add(inn);
    ears.push({ p, sd });
  }
  // braccia: spalla -> gomito -> zampa (con dito e pollice)
  const arms = [];
  for (const sd of [-1, 1]) {
    const sh = new THREE.Group(); sh.position.set(sd * 0.25, 0.48, 0); torso.add(sh);
    sh.add(mesh(low(new THREE.CylinderGeometry(0.06, 0.055, 0.3, 6)), fur, 0, -0.15, 0));
    const el = new THREE.Group(); el.position.y = -0.3; sh.add(el);
    el.add(mesh(low(new THREE.CylinderGeometry(0.055, 0.05, 0.28, 6)), fur, 0, -0.14, 0));
    const paw = new THREE.Group(); paw.position.y = -0.3; el.add(paw);
    paw.add(mesh(low(new THREE.IcosahedronGeometry(0.065, 0)), furL, 0, -0.02, 0));
    const finger = mesh(new THREE.BoxGeometry(0.03, 0.1, 0.03), furL, 0, -0.09, 0.02); paw.add(finger);
    const thumb = mesh(new THREE.BoxGeometry(0.03, 0.08, 0.03), furL, -sd * 0.05, 0.01, 0.03); paw.add(thumb);
    const grip = new THREE.Group(); grip.position.set(0, -0.06, 0.03); paw.add(grip);   // punto dove si tengono gli oggetti
    arms.push({ sh, el, paw, finger, thumb, grip, sd, L1: 0.3, L2: 0.3 });
  }
  // coda: 3 segmenti, il ciuffo segue in ritardo
  const tail = []; let parent = hips;
  for (let k = 0; k < 3; k++) {
    const p = new THREE.Group(); p.position.set(0, k ? 0.17 : 0.04, k ? 0 : -0.2); parent.add(p);
    const seg = mesh(low(new THREE.ConeGeometry(0.08 + (k === 1 ? 0.03 : 0), 0.22, 6)), k === 2 ? furL : fur, 0, 0.1, 0);
    seg.rotation.x = Math.PI; seg.scale.set(1, 1, 1); p.add(seg);
    tail.push(p); parent = p;
  }
  tail[0].rotation.x = -2.2;

  root.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });

  const W = { root, hips, torso, neck, head, jaw, inner, tongue, teeth, eyes, ears, arms, legs, tail, flapPivot };

  const vA = new THREE.Vector3(), vB = new THREE.Vector3(), vC = new THREE.Vector3(), q = new THREE.Quaternion(), q2 = new THREE.Quaternion();
  const DOWN = new THREE.Vector3(0, -1, 0);
  // IK a 2 ossa verso un punto del mondo; pole = direzione (mondo) verso cui piega il gomito
  W.reach = (i, target, pole) => {
    const a = arms[i];
    root.updateMatrixWorld(true);
    const S = a.sh.getWorldPosition(vA);
    const T = vB.copy(target);
    const d0 = T.clone().sub(S); let d = d0.length();
    const sc = root.scale.x, L1 = a.L1 * sc, L2 = a.L2 * sc;
    const Lmax = L1 + L2 - 0.005; if (d > Lmax) { d0.multiplyScalar(Lmax / d); d = Lmax; }
    const dir = d0.clone().normalize();
    const cosA = Math.min(1, Math.max(-1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)));
    const A = Math.acos(cosA);
    const p = pole.clone().sub(dir.clone().multiplyScalar(pole.dot(dir)));
    if (p.lengthSq() < 1e-6) p.set(0, -1, 0); p.normalize();
    const u = dir.clone().multiplyScalar(Math.cos(A)).add(p.clone().multiplyScalar(Math.sin(A))).normalize();
    const E = S.clone().add(u.clone().multiplyScalar(L1));
    const f = S.clone().add(d0).sub(E).normalize();
    const qW = new THREE.Quaternion().setFromUnitVectors(DOWN, u);
    a.sh.parent.getWorldQuaternion(q);
    a.sh.quaternion.copy(q.clone().invert().multiply(qW));
    const axis = new THREE.Vector3().crossVectors(u, f);
    const ang = Math.asin(Math.min(1, axis.length()));
    const ang2 = u.dot(f) < 0 ? Math.PI - ang : ang;
    if (axis.lengthSq() > 1e-9) {
      axis.normalize().applyQuaternion(qW.clone().invert());
      a.el.quaternion.setFromAxisAngle(axis, ang2);
    } else a.el.quaternion.identity();
  };
  // espressione e bocca
  W.face = ({ jaw = 0, width = 1, round = 0, browL = 0, browR = 0, openL = 1, openR = 1, ears: e = 0, look = [0, 0] }) => {
    W.jaw.rotation.x = jaw * 0.55;
    W.inner.scale.set(width * (1 - 0.35 * round), 0.35 + jaw * 1.2, 1);
    W.inner.position.y = -0.03 - jaw * 0.03;
    W.tongue.position.y = -0.05 - jaw * 0.05; W.tongue.visible = jaw > 0.25;
    W.teeth.visible = jaw > 0.08; W.teeth.scale.x = width * (1 - 0.4 * round);
    for (const ey of eyes) {
      const b = ey.sd < 0 ? browR : browL, op = ey.sd < 0 ? openR : openL;
      ey.brow.position.y = 0.085 + 0.03 * b; ey.brow.rotation.z = ey.sd * (-0.25 * b + (b < 0 ? 0.2 : 0));
      const cl = 1 - Math.max(0, Math.min(1, op));
      ey.lid.visible = cl > 0.05; ey.lid.scale.y = Math.max(0.05, cl); ey.lid.position.y = 0.065 - 0.12 * cl;
      ey.pup.visible = ey.glint.visible = op > 0.25;
      ey.pup.position.x = look[0] * 0.012; ey.pup.position.y = -0.004 + look[1] * 0.01;
    }
    for (const ea of ears) { ea.p.rotation.z = -ea.sd * (0.35 - 0.3 * e); ea.p.rotation.x = -0.25 + 0.3 * e; }
  };
  W.hand = (i, kind) => {          // 'fist' | 'point' | 'thumb' | 'open'
    const a = arms[i];
    a.finger.visible = kind === 'point' || kind === 'open';
    a.thumb.visible = kind === 'thumb' || kind === 'open';
    a.thumb.position.y = kind === 'thumb' ? 0.06 : 0.01;
    a.thumb.rotation.z = kind === 'thumb' ? 0 : a.sd * 0.6;
  };
  W.hand(0, 'fist'); W.hand(1, 'fist');
  W.face({});
  return W;
}
