// Romani antichi low poly: tunica, toga, stola, gladiatori. Varianti con seme fisso (colori, altezza, capelli).
// Ogni figura guarda verso +z, piedi a y = 0, ha userData.animate(fase, modo) con modo 'walk' | 'talk' | 'cheer' | 'fight' | 'idle'.
import * as THREE from '../vendor/three/three.module.js';
import { color } from './kit.js';
import { hash } from './pixel.js';

const TUNICS = ['#d23424', '#e0c020', '#a17363', '#d0c050', '#419c95', '#ca8c43', '#76c1ae', '#c78577', '#ecac7e'];
const STOLAS = ['#c182a4', '#4994c6', '#e99a9d', '#7cba44', '#f4d13c', '#a34551'];
const SKINS = ['#e49e74', '#cc7c56', '#a85a3e', '#f4c09a', '#d27c50'];
const HAIR = ['#241216', '#3e171e', '#4b2c0f', '#817788', '#120a0e'];

const box = (w, h, d, c, x, y, z, parent) => {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), c); m.position.set(x, y, z);
  m.castShadow = true; m.receiveShadow = true; parent.add(m); return m;
};
const cone = (rt, rb, h, seg, c, x, y, z, parent) => {
  const g = new THREE.CylinderGeometry(rt, rb, h, seg).toNonIndexed(); g.computeVertexNormals();
  const m = new THREE.Mesh(g, c); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; parent.add(m); return m;
};

// kind: 'tunic' | 'toga' | 'stola' | 'gladiator' | 'soldier'
export function roman(seed = 1, kind = 'tunic', scale = 1) {
  const r = (k) => hash(seed, k, 31);
  const g = new THREE.Group();
  const skin = color(SKINS[Math.floor(r(1) * SKINS.length)]);
  const hair = color(HAIR[Math.floor(r(2) * HAIR.length)]);
  const sandal = color('#4e2218');
  const cloth = color(kind === 'toga' ? '#fff6ec' : kind === 'stola' ? STOLAS[Math.floor(r(3) * STOLAS.length)]
    : kind === 'gladiator' ? '#d0af90' : kind === 'soldier' ? '#ac1f1f' : TUNICS[Math.floor(r(3) * TUNICS.length)]);
  const H = 0.92 + 0.14 * r(4);
  const body = new THREE.Group(); g.add(body);
  // gambe
  const legs = [];
  for (const sd of [-1, 1]) {
    const l = new THREE.Group(); l.position.set(sd * 0.1, 0.82, 0); body.add(l);
    box(0.13, 0.8, 0.14, skin, 0, -0.4, 0, l);
    box(0.15, 0.06, 0.24, sandal, 0, -0.79, 0.04, l);
    legs.push(l);
  }
  // veste: tunica al ginocchio, stola alla caviglia, gladiatore perizoma
  const long = kind === 'stola' || kind === 'toga';
  const skirtH = long ? 0.85 : kind === 'gladiator' ? 0.22 : 0.42;
  cone(0.2, long ? 0.3 : 0.26, skirtH, 7, cloth, 0, 1.0 - skirtH / 2 + (kind === 'gladiator' ? 0 : 0.02), 0, body);
  const torso = cone(0.19, 0.22, 0.55, 7, kind === 'gladiator' ? skin : cloth, 0, 1.28, 0, body);
  if (kind === 'toga') {          // drappeggio diagonale sopra la spalla sinistra
    const d = box(0.5, 0.95, 0.06, color('#f4e1cd'), 0.02, 1.15, 0.13, body); d.rotation.z = 0.55;
    const s = box(0.14, 0.4, 0.3, color('#fff6ec'), 0.2, 1.42, 0, body);
    const stripe = box(0.5, 0.04, 0.065, color('#762c41'), 0.0, 1.0, 0.13, body); stripe.rotation.z = 0.55;
  }
  if (kind === 'soldier') {
    box(0.42, 0.4, 0.3, color('#b89418'), 0, 1.3, 0, body);
  }
  if (kind === 'gladiator') {
    box(0.42, 0.06, 0.3, color('#4b2c0f'), 0, 1.02, 0, body);   // cintura
  }
  // testa
  const head = new THREE.Group(); head.position.set(0, 1.66, 0); body.add(head);
  box(0.24, 0.27, 0.24, skin, 0, 0, 0, head);
  box(0.06, 0.06, 0.05, skin, 0, -0.02, 0.14, head);
  if (kind === 'gladiator' || kind === 'soldier') {
    const helm = box(0.3, 0.2, 0.3, color('#cac4cc'), 0, 0.08, 0, head);
    const crest = box(0.06, 0.16, 0.3, color(kind === 'soldier' ? '#d23424' : '#f4d13c'), 0, 0.24, 0, head);
    if (kind === 'gladiator') box(0.26, 0.12, 0.04, color('#aba1ac'), 0, -0.03, 0.14, head);  // visiera a griglia
  } else if (kind === 'stola') {
    box(0.28, 0.14, 0.28, hair, 0, 0.11, -0.02, head);
    box(0.16, 0.14, 0.12, hair, 0, 0.06, -0.16, head);        // crocchia
  } else {
    box(0.26, 0.08, 0.26, hair, 0, 0.13, -0.01, head);
    if (r(6) > 0.6) box(0.24, 0.07, 0.04, hair, 0, -0.11, 0.12, head);   // barba
  }
  // braccia
  const arms = [];
  for (const sd of [-1, 1]) {
    const a = new THREE.Group(); a.position.set(sd * 0.27, 1.5, 0); body.add(a);
    box(0.11, 0.3, 0.12, kind === 'gladiator' ? skin : cloth, 0, -0.14, 0, a);
    const fore = new THREE.Group(); fore.position.y = -0.29; a.add(fore);
    box(0.1, 0.3, 0.11, skin, 0, -0.14, 0, fore);
    arms.push({ a, fore });
  }
  let weapon = null, shield = null;
  if (kind === 'gladiator' || kind === 'soldier') {
    weapon = new THREE.Group(); weapon.position.y = -0.3; arms[0].fore.add(weapon);
    box(0.04, 0.5, 0.03, color('#d1c9cb'), 0, -0.25, 0.08, weapon);
    box(0.12, 0.03, 0.06, color('#7d580e'), 0, -0.02, 0.08, weapon);
    shield = box(0.08, 0.8, 0.55, color(kind === 'soldier' ? '#ac1f1f' : (r(7) > 0.5 ? '#2a66aa' : '#d23424')), 0.1, -0.15, 0.1, arms[1].fore);
    box(0.09, 0.12, 0.12, color('#f4d13c'), 0.1, -0.15, 0.1, arms[1].fore);
  }
  g.scale.setScalar(scale * H);
  const amp = 0.8 + 0.4 * r(8);
  g.userData.animate = (ph, mode = 'walk') => {
    const s = Math.sin(ph * Math.PI * 2);
    body.position.y = 0; body.rotation.set(0, 0, 0); head.rotation.set(0, 0, 0);
    for (const l of legs) l.rotation.x = 0;
    for (const { a, fore } of arms) { a.rotation.set(0, 0, 0); fore.rotation.set(0, 0, 0); }
    if (mode === 'walk') {
      legs[0].rotation.x = s * 0.5 * amp; legs[1].rotation.x = -s * 0.5 * amp;
      arms[0].a.rotation.x = -s * 0.4; arms[1].a.rotation.x = s * 0.4;
      body.position.y = Math.abs(Math.cos(ph * Math.PI * 2)) * 0.03;
    } else if (mode === 'talk') {
      arms[0].a.rotation.x = -0.9 - 0.4 * Math.max(0, s); arms[0].fore.rotation.x = -0.6;
      arms[1].a.rotation.z = 0.2 + 0.15 * Math.sin(ph * Math.PI * 4);
      head.rotation.y = 0.25 * Math.sin(ph * Math.PI * 2 * 0.5); head.rotation.x = 0.08 * s;
    } else if (mode === 'cheer') {
      const up = Math.max(0, s);
      arms[0].a.rotation.z = -2.6 * (0.5 + 0.5 * up); arms[1].a.rotation.z = 2.6 * (0.5 + 0.5 * up);
      body.position.y = 0.08 * up;
    } else if (mode === 'fight') {
      const sw = Math.sin(ph * Math.PI * 2);
      arms[0].a.rotation.x = -1.2 - 0.9 * Math.max(0, sw); arms[0].fore.rotation.x = -0.5 + 0.6 * Math.max(0, sw);
      arms[1].a.rotation.x = -1.1; arms[1].a.rotation.z = 0.3;
      legs[0].rotation.x = 0.35; legs[1].rotation.x = -0.35;
      body.rotation.y = 0.25 * sw; body.position.y = 0.04 * Math.abs(sw);
    } else {
      head.rotation.y = 0.2 * Math.sin(ph * Math.PI * 2);
      arms[0].a.rotation.z = -0.08; arms[1].a.rotation.z = 0.08;
    }
  };
  g.userData.animate(0, 'idle');
  return g;
}
