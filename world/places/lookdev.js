// Fase 2 - look development: colline toscane, casale, cipressi, pino, strada bianca, sole al tramonto.
// spec.look: "A" palette completa + dithering, "B" colori pieni (poco dithering) più saturi,
//            "C" ora dorata accentuata con ombre fredde e nebbia più forte.
import { skyDome, cloud } from '../lib/pixel.js';
import { terrain, farmhouse, cypress, umbrellaPine, road, shadowy } from '../lib/kit.js';

export async function create(spec, { THREE, W, H }) {
  const look = spec.look || 'B';
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(38, W / H, 0.5, 900);
  const sunDir = new THREE.Vector3(-0.6, 0.12, -1).normalize();
  const sky = skyDome(look === 'C' ? 'alba' : 'cielo', { sunDir, hor: 0.96, top: 0.08 });
  sky.userData.noNormals = true; scene.add(sky);
  const hemi = new THREE.HemisphereLight(look === 'C' ? 0xffc0a0 : 0xffd9b0, look === 'C' ? 0x4a5490 : 0x7a3440, look === 'B' ? 0.9 : 0.75);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xffc080, look === 'B' ? 2.2 : 1.8);
  sun.position.copy(sunDir.clone().multiplyScalar(-1).multiplyScalar(-60)).add(new THREE.Vector3(0, 30, 0));
  sun.position.set(-40, 22, -50);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  Object.assign(sun.shadow.camera, { left: -40, right: 40, top: 40, bottom: -40, near: 1, far: 200 });
  scene.add(sun);
  const h = (x, z) => 2.2 * Math.sin(x * 0.07) * Math.cos(z * 0.05) + 3.5 * Math.sin(z * 0.03 + 1) + 0.04 * x;
  scene.add(terrain(220, 220, 44, 44, h, 'grass', 2.5));
  const pts = [[-4, 16], [-2, 6], [2, -4], [-1, -14], [3, -26], [1, -40]].map(([x, z]) => new THREE.Vector3(x, h(x, z), z));
  scene.add(road(pts, 2.2, 'gravel'));
  const house = farmhouse(8, 5, 6); house.position.set(9, h(9, -30), -30); house.rotation.y = -0.4; scene.add(house);
  for (let i = 0; i < 9; i++) {
    const x = 3.5 + (i % 2) * -8.5, z = 4 - i * 5.5;
    const c = cypress(5.5 + (i % 3), 0.55); c.position.set(x, h(x, z), z); scene.add(c);
  }
  const pine = umbrellaPine(7, 3.2); pine.position.set(-12, h(-12, -18), -18); scene.add(pine);
  for (let k = 0; k < 6; k++) {
    const cl = cloud(THREE, 60 + k * 6, 30, look === 'C' ? 'alba' : 'cielo', k + 1, 0.45 + 0.05 * k);
    cl.position.set(-150 + k * 60, 60 + (k % 3) * 18, -300 - (k % 2) * 60); scene.add(cl);
  }
  const fog = look === 'C' ? [0.98, 0.72, 0.68] : [1.0, 0.78, 0.5];
  return {
    scene, camera,
    post: { fogColor: fog, fogNear: 25, fogFar: 260, fogSteps: 4, fogMax: look === 'C' ? 0.75 : 0.6,
            dither: spec.postDither ?? 1.0, sat: look === 'B' ? 1.2 : 1.05, ditherBias: look === 'B' ? 0.55 : 0.35 },
    update(t) {
      const a = t * 0.06;
      camera.position.set(-1 + Math.sin(a) * 3, h(-1, 30) + 3.5, 30 - t * 1.2);
      camera.lookAt(3, h(3, -24) + 3.5, -24);
    },
  };
}
