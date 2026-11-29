// Persone a blocchi per le folle di sfondo (istanze leggere) e piccioni.
import * as THREE from '../vendor/three/three.module.js';
import { color, shadowy } from './kit.js';
import { hash } from './pixel.js';

const SHIRTS = ['#cc3424', '#2a66aa', '#f4c63c', '#fbf2dc', '#1d5c63', '#e49a92', '#46702a', '#7e2c3a'];
const PANTS = ['#2a406e', '#4e2218', '#3a3440', '#ccaa88', '#1e2c50'];
const SKINS = ['#e49e74', '#cc7c56', '#a85a3e', '#f4c09a'];

export function walker(seed = 1, scale = 1) {
  const g = new THREE.Group();
  const shirt = color(SHIRTS[Math.floor(hash(seed, 1, 3) * SHIRTS.length)]);
  const pants = color(PANTS[Math.floor(hash(seed, 2, 3) * PANTS.length)]);
  const skin = color(SKINS[Math.floor(hash(seed, 3, 3) * SKINS.length)]);
  const hair = color(hash(seed, 4, 3) > 0.7 ? '#b4acb2' : '#241216');
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.62, 0.26), shirt); body.position.y = 1.18; g.add(body);
  const head = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.28, 0.24), skin); head.position.y = 1.65; g.add(head);
  const hr = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.1, 0.26), hair); hr.position.y = 1.8; g.add(hr);
  const legs = [], arms = [];
  for (const sd of [-1, 1]) {
    const l = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.86, 0.18), pants); l.geometry.translate(0, -0.43, 0);
    l.position.set(sd * 0.11, 0.88, 0); g.add(l); legs.push(l);
    const a = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.58, 0.14), shirt); a.geometry.translate(0, -0.29, 0);
    a.position.set(sd * 0.28, 1.46, 0); g.add(a); arms.push(a);
  }
  g.scale.setScalar(scale);
  g.userData.animate = (ph) => {
    const s = Math.sin(ph * Math.PI * 2);
    legs[0].rotation.x = s * 0.5; legs[1].rotation.x = -s * 0.5;
    arms[0].rotation.x = -s * 0.4; arms[1].rotation.x = s * 0.4;
  };
  return shadowy(g);
}

export function pigeon() {
  const g = new THREE.Group();
  const grey = color('#8a828c'), dark = color('#3a3440');
  const b = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.12, 0.3), grey); g.add(b);
  const h = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.1, 0.1), dark); h.position.set(0, 0.06, 0.17); g.add(h);
  const wings = [];
  for (const sd of [-1, 1]) {
    const w = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.02, 0.16), grey); w.geometry.translate(sd * 0.17, 0, 0);
    w.position.set(sd * 0.06, 0.04, 0); g.add(w); wings.push(w);
  }
  g.userData.flap = (ph) => { const a = Math.sin(ph * Math.PI * 2) * 0.9; wings[0].rotation.z = -a; wings[1].rotation.z = a; };
  return g;
}
