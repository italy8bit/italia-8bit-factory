// Scheda di controllo della mascotte: fondo crema, luce frontale morbida. t sceglie la vista:
// 0 base fronte, 1 base 3/4, 2 base profilo, 3 mafioso fronte, 4 mafioso 3/4, 5 mafioso primo piano.
import * as THREE from '../vendor/three/three.module.js';
import { createMascot, MASCOT_COLORS } from '../lib/mascot.js';

export async function create(spec, { W, H }) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#f7efd8');
  const camera = new THREE.PerspectiveCamera(20, W / H, 0.1, 100);
  scene.add(new THREE.HemisphereLight(0xffffff, 0xd8c0a0, 1.3));
  const key = new THREE.DirectionalLight(0xfff4e0, 1.6); key.position.set(-2, 4, 5); scene.add(key);
  const base = createMascot({ outfit: 'base' }), maf = createMascot({ outfit: 'mafioso' });
  scene.add(base.root); scene.add(maf.root);
  const tpose = (w) => {
    w.face({ brows: [0.1, 0.1] });
    w.root.updateMatrixWorld(true);
    for (let i = 0; i < 2; i++) {
      const sd = i === 0 ? -1 : 1;
      w.reach(i, w.root.localToWorld(new THREE.Vector3(sd * 0.36, 0.55, 0.06)), new THREE.Vector3(sd, -1, -0.5));
    }
  };
  return {
    scene, camera, paletteAdd: MASCOT_COLORS,
    post: { outline: 1.0, dither: 1.0, ditherBias: 0.55, sat: 1.0, fogMax: 0.0, ink: [0x27 / 255, 0x1d / 255, 0x19 / 255] },
    update(t) {
      const v = Math.round(t);
      const w = v < 3 ? base : maf;
      base.root.visible = v < 3; maf.root.visible = v >= 3;
      w.root.rotation.y = [0, -0.7, -1.57, 0, -0.6, 0][v];
      tpose(w);
      if (v === 5) { camera.position.set(0, 1.2, 3.2); camera.lookAt(0, 1.15, 0); camera.fov = 12; }
      else { camera.position.set(0, 0.85, 6.2); camera.lookAt(0, 0.78, 0); camera.fov = 16; }
      camera.updateProjectionMatrix();
    },
  };
}
