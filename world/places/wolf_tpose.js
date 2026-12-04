// Scheda del lupo a superficie unica con scheletro (world/lib/wolfsdf.js): fondo bianco, luce frontale.
// t = 0 fronte, 1 profilo, 2 retro (T-pose); 3 fronte in posa, 4 tre quarti in posa (prova delle giunture);
// 5 primo piano degli occhi.
import * as THREE from '../vendor/three/three.module.js';
import { createWolfSDF, WOLF_COLORS, MOUTH_SHAPES } from '../lib/wolfsdf.js';

// posa di prova: saluta con la destra, sinistra giù, testa inclinata, gamba avanti, coda che sventola
export const TEST_POSE = {
  head: [0.08, 0.35, 0.18], chest: [0, 0.1, 0], spine: [0.05, 0, 0],
  armR_up: [0, 0.25, -0.12], armR_lo: [0, 0.15, -0.95], handR: [0, 0, -0.35],
  armL_up: [0, -0.3, -1.25], armL_lo: [0, -0.6, -0.4],
  legL_up: [-0.55, 0, 0.08], legL_lo: [0.7, 0, 0], footL: [-0.15, 0, 0],
  legR_up: [0.1, 0, -0.05],
  tail1: [0, 0.6, 0.1], tail2: [0, 0.3, -0.25], tail3: [0, 0.2, -0.3], tail4: [0, 0, -0.3],
};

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
      if (v >= 10) {                                   // primo piano del viso con una forma della bocca
        const names = ['SMILE', 'BMP', ...Object.keys(MOUTH_SHAPES)];
        wolf.pose({}); wolf.root.rotation.y = 0;
        wolf.face({ mouth: names[v - 10] || 'SMILE', brows: [0.15, 0.15] });
        camera.fov = 2.6; camera.position.set(0, 1.04, 11); camera.lookAt(0, 1.04, 0); camera.updateProjectionMatrix();
        return;
      }
      wolf.face({});
      wolf.pose(v === 3 || v === 4 ? TEST_POSE : {});
      wolf.root.rotation.y = [0, Math.PI / 2, Math.PI, 0, -0.6, 0][v] || 0;
      camera.fov = v === 5 ? 1.9 : 8.3;
      camera.position.set(0, v === 5 ? 1.1 : 0.79, 11); camera.lookAt(0, v === 5 ? 1.1 : 0.79, 0); camera.updateProjectionMatrix();
    },
  };
}
