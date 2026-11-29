// Scheda T-pose del lupo a superficie unica (world/lib/wolfsdf.js): fondo bianco, luce frontale.
// t = 0 fronte, 1 profilo (muso a destra), 2 retro.
import * as THREE from '../vendor/three/three.module.js';
import { createWolfSDF, WOLF_COLORS } from '../lib/wolfsdf.js';

export async function create(spec, { W, H }) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#ffffff');
  const camera = new THREE.PerspectiveCamera(8.3, W / H, 0.5, 100);
  scene.add(new THREE.HemisphereLight(0xffffff, 0xe0d0c0, 1.55));
  const key = new THREE.DirectionalLight(0xfff4e8, 1.25); key.position.set(-3, 5, 6); scene.add(key);
  const wolf = createWolfSDF({ cell: spec.cell || 0.016 });
  console.log('triangoli della superficie unica: ' + wolf.triangles);
  scene.add(wolf.root);
  return {
    scene, camera, paletteAdd: WOLF_COLORS,
    post: { outline: 1.0, dither: 1.0, ditherBias: 0.55, sat: 1.0, fogMax: 0.0, ink: [0x27 / 255, 0x1d / 255, 0x19 / 255] },
    update(t) {
      const v = Math.round(t);
      wolf.root.rotation.y = [0, Math.PI / 2, Math.PI][v] || 0;
      const d = 11;
      camera.position.set(0, 0.79, d); camera.lookAt(0, 0.79, 0); camera.updateProjectionMatrix();
    },
  };
}
